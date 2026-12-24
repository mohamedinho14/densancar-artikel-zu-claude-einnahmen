#include "Tuktuk.h"
#include "Camera/CameraComponent.h"
#include "CollisionQueryParams.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/HitResult.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpringArmComponent.h"
#include "InputCoreTypes.h"

namespace
{
	// Halbe Hoehe des Kastens und Abstand seiner Unterkante zum Boden
	constexpr float KastenHalb = 70.f;
	constexpr float Bodenfrei = 22.f;
}

ATuktuk::ATuktuk()
{
	PrimaryActorTick.bCanEverTick = true;

	Kasten = CreateDefaultSubobject<UBoxComponent>(TEXT("Kasten"));
	Kasten->SetBoxExtent(FVector(125.f, 62.f, KastenHalb));
	Kasten->SetCollisionProfileName(TEXT("Pawn"));
	SetRootComponent(Kasten);

	Aufbau = CreateDefaultSubobject<USceneComponent>(TEXT("Aufbau"));
	Aufbau->SetupAttachment(Kasten);
	Aufbau->SetRelativeLocation(FVector(0.f, 0.f, -(KastenHalb + Bodenfrei)));

	Koerper = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Koerper"));
	Fahrer = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Fahrer"));
	Fahrgast = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Fahrgast"));
	UStaticMeshComponent* Teile[] = { Koerper.Get(), Fahrer.Get(), Fahrgast.Get() };
	for (UStaticMeshComponent* Teil : Teile)
	{
		Teil->SetupAttachment(Aufbau);
		Teil->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	}
	Fahrer->SetRelativeLocation(FVector(13.f, 0.f, 74.f));
	Fahrgast->SetRelativeLocation(FVector(-62.f, 0.f, 30.f));

	Arm = CreateDefaultSubobject<USpringArmComponent>(TEXT("Arm"));
	Arm->SetupAttachment(Kasten);
	Arm->TargetArmLength = 520.f;
	Arm->SocketOffset = FVector(0.f, 0.f, 110.f);
	Arm->bEnableCameraLag = true;
	Arm->CameraLagSpeed = 9.f;
	Arm->bEnableCameraRotationLag = true;
	Arm->CameraRotationLagSpeed = 5.f;
	Arm->ProbeSize = 14.f;

	Kamera = CreateDefaultSubobject<UCameraComponent>(TEXT("Kamera"));
	Kamera->SetupAttachment(Arm);
	Kamera->SetFieldOfView(82.f);
}

void ATuktuk::BeginPlay()
{
	Super::BeginPlay();
	// Die Netze legt Content/Python/aufbau.py unter /Game/Alexandria/Spiel ab
	Koerper->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Alexandria/Spiel/Tuktuk.Tuktuk")));
	Fahrer->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Alexandria/Spiel/Karim.Karim")));
	Fahrgast->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Alexandria/Spiel/Fahrgast.Fahrgast")));
	ZeigeFahrgast(false);
}

void ATuktuk::ZeigeFahrgast(bool bAn)
{
	Fahrgast->SetVisibility(bAn);
}

bool ATuktuk::Boden(const FVector& Lokal, float& Hoehe) const
{
	const FVector P = GetActorLocation() + FRotator(0.f, GetActorRotation().Yaw, 0.f).RotateVector(Lokal);
	FCollisionQueryParams Q(SCENE_QUERY_STAT(TuktukBoden), true, this);
	FHitResult H;
	if (!GetWorld()->LineTraceSingleByChannel(H, P + FVector(0.f, 0.f, 40.f), P - FVector(0.f, 0.f, 400.f), ECC_Visibility, Q))
	{
		return false;
	}
	Hoehe = H.ImpactPoint.Z;
	return true;
}

void ATuktuk::Tick(float Dt)
{
	Super::Tick(Dt);
	Dt = FMath::Min(Dt, 0.05f);

	float Gas = 0.f, Lenk = 0.f, MausX = 0.f, MausY = 0.f;
	bool bHand = false;
	const APlayerController* PC = Cast<APlayerController>(GetController());
	if (PC && bFrei)
	{
		Gas = (PC->IsInputKeyDown(EKeys::W) || PC->IsInputKeyDown(EKeys::Up) ? 1.f : 0.f) - (PC->IsInputKeyDown(EKeys::S) || PC->IsInputKeyDown(EKeys::Down) ? 1.f : 0.f);
		Gas += PC->GetInputAnalogKeyState(EKeys::Gamepad_RightTriggerAxis) - PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftTriggerAxis);
		Lenk = (PC->IsInputKeyDown(EKeys::D) || PC->IsInputKeyDown(EKeys::Right) ? 1.f : 0.f) - (PC->IsInputKeyDown(EKeys::A) || PC->IsInputKeyDown(EKeys::Left) ? 1.f : 0.f);
		Lenk += PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftX);
		bHand = PC->IsInputKeyDown(EKeys::SpaceBar) || PC->IsInputKeyDown(EKeys::Gamepad_FaceButton_Bottom);
		PC->GetInputMouseDelta(MausX, MausY);
	}
	Gas = FMath::Clamp(Gas, -1.f, 1.f);
	Lenk = FMath::Clamp(Lenk, -1.f, 1.f);

	// Laengs: gegen die Fahrtrichtung = bremsen, sonst beschleunigen; Luft- und Rollwiderstand
	if (bHand || Gas * Tempo < -1.f)
	{
		Tempo = FMath::FInterpConstantTo(Tempo, 0.f, Dt, Bremse);
	}
	else if (FMath::Abs(Gas) > 0.05f)
	{
		const float Ziel = Gas > 0.f ? MaxTempo * Gas : MaxTempo * 0.3f * Gas;
		const float Kraft = Beschleunigung * FMath::Max(0.12f, 1.f - FMath::Abs(Tempo) / MaxTempo);
		Tempo = FMath::FInterpConstantTo(Tempo, Ziel, Dt, Kraft);
	}
	else
	{
		Tempo = FMath::FInterpConstantTo(Tempo, 0.f, Dt, 160.f);
	}

	// Lenkung: bei hohem Tempo weniger Einschlag (Einspurmodell)
	const float Einschlag = MaxLenkung * FMath::Lerp(1.f, 0.32f, FMath::Clamp(FMath::Abs(Tempo) / MaxTempo, 0.f, 1.f));
	Lenkung = FMath::FInterpTo(Lenkung, Lenk * Einschlag, Dt, 7.f);
	const float Gierrate = Tempo / Radstand * FMath::Tan(FMath::DegreesToRadians(Lenkung));
	FRotator Rot(0.f, GetActorRotation().Yaw + FMath::RadiansToDegrees(Gierrate) * Dt, 0.f);
	SetActorRotation(Rot);

	// Vorwaerts mit Kollision, an Waenden entlangrutschen
	const FVector Weg = Rot.Vector() * Tempo * Dt;
	FHitResult H;
	AddActorWorldOffset(Weg, true, &H);
	if (H.bBlockingHit && !H.bStartPenetrating)
	{
		const float Frontal = FMath::Abs(FVector::DotProduct(H.Normal, Rot.Vector()));
		const FVector Rest = FVector::VectorPlaneProject(Weg * (1.f - H.Time), H.Normal);
		AddActorWorldOffset(FVector(Rest.X, Rest.Y, 0.f), true);
		Tempo *= FMath::Lerp(0.985f, -0.18f, FMath::Clamp(Frontal, 0.f, 1.f));
	}
	else if (H.bStartPenetrating)
	{
		AddActorWorldOffset(H.Normal * (H.PenetrationDepth + 1.f), false);
		Tempo *= 0.5f;
	}

	// Hoehe und Neigung aus drei Radpunkten: vorn Mitte, hinten links, hinten rechts
	float V = 0.f, L = 0.f, R = 0.f;
	float NeigungX = 0.f, NeigungY = 0.f;
	if (Boden(FVector(110.f, 0.f, 0.f), V) && Boden(FVector(-90.f, -55.f, 0.f), L) && Boden(FVector(-90.f, 55.f, 0.f), R))
	{
		const float Soll = V * 0.45f + (L + R) * 0.275f + KastenHalb + Bodenfrei;
		FVector P = GetActorLocation();
		if (P.Z > Soll + 6.f)
		{
			Fall += 980.f * Dt;
			P.Z = FMath::Max(Soll, P.Z - Fall * Dt);
		}
		else
		{
			Fall = 0.f;
			P.Z = FMath::FInterpTo(P.Z, Soll, Dt, 16.f);
		}
		SetActorLocation(P, false);
		NeigungX = FMath::RadiansToDegrees(FMath::Atan2(V - (L + R) * 0.5f, 200.f));
		NeigungY = FMath::RadiansToDegrees(FMath::Atan2(L - R, 110.f));
	}

	// Aufbau federt: Nicken beim Bremsen, Wanken in Kurven, leichtes Ruetteln vom Einzylinder
	const float Seitlich = FMath::Clamp(Gierrate * Tempo / 980.f, -0.6f, 0.6f);
	const float Zeit = GetWorld()->GetTimeSeconds();
	const float Ruetteln = 0.12f * FMath::Sin(Zeit * 71.f) + 0.25f * FMath::Sin(Zeit * 9.f) * FMath::Abs(Tempo) / MaxTempo;
	const FRotator Soll(NeigungX + Gas * 1.2f, 0.f, NeigungY - Seitlich * 9.f + Ruetteln);
	Aufbau->SetRelativeRotation(FMath::RInterpTo(Aufbau->GetRelativeRotation(), Soll, Dt, 9.f));

	// Kamera: Maus schaut sich um, beim Fahren kommt sie langsam hinter das Tuktuk zurueck
	Blick.X = FMath::Clamp(Blick.X + MausX * 2.2f, -170.f, 170.f);
	Blick.Y = FMath::Clamp(Blick.Y + MausY * 1.6f, -35.f, 25.f);
	if (FMath::Abs(Tempo) > 200.f && FMath::Abs(MausX) < 0.01f)
	{
		Blick = FMath::Vector2DInterpTo(Blick, FVector2D::ZeroVector, Dt, 1.6f);
	}
	Arm->SetRelativeRotation(FRotator(-8.f + Blick.Y, Blick.X, 0.f));
	Kamera->SetFieldOfView(FMath::FInterpTo(Kamera->FieldOfView, 82.f + 8.f * FMath::Abs(Tempo) / MaxTempo, Dt, 3.f));
}
