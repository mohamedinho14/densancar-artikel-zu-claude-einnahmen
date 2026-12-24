#include "Mission.h"
#include "Anzeige.h"
#include "Tuktuk.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace
{
	TSharedPtr<FJsonObject> LiesJson(const FString& Datei)
	{
		FString Roh;
		TSharedPtr<FJsonObject> Obj;
		if (!FFileHelper::LoadFileToString(Roh, *(FPaths::ProjectContentDir() / TEXT("Daten") / Datei)))
		{
			UE_LOG(LogTemp, Error, TEXT("Alexandria: %s fehlt in Content/Daten"), *Datei);
			return nullptr;
		}
		const TSharedRef<TJsonReader<>> Leser = TJsonReaderFactory<>::Create(Roh);
		if (!FJsonSerializer::Deserialize(Leser, Obj))
		{
			UE_LOG(LogTemp, Error, TEXT("Alexandria: %s ist kein gueltiges JSON"), *Datei);
			return nullptr;
		}
		return Obj;
	}

	FVector AlsVektor(const TArray<TSharedPtr<FJsonValue>>& A)
	{
		return A.Num() < 3 ? FVector::ZeroVector : FVector(A[0]->AsNumber(), A[1]->AsNumber(), A[2]->AsNumber());
	}
}

AMission::AMission()
{
	PrimaryActorTick.bCanEverTick = true;
	SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Wurzel")));

	Wartender = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Wartender"));
	Wartender->SetupAttachment(RootComponent);
	Wartender->SetCollisionEnabled(ECollisionEnabled::NoCollision);

	// Gelbes Licht markiert den Zielpunkt
	Licht = CreateDefaultSubobject<UPointLightComponent>(TEXT("Licht"));
	Licht->SetupAttachment(RootComponent);
	Licht->SetRelativeLocation(FVector(0.f, 0.f, 120.f));
	Licht->SetLightColor(FLinearColor(1.f, 0.7f, 0.05f));
	Licht->SetIntensity(60000.f);
	Licht->SetAttenuationRadius(600.f);
}

void AMission::BeginPlay()
{
	Super::BeginPlay();
	Zufall.Initialize(1984);
	Wartender->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Alexandria/Spiel/Wartender.Wartender")));
	Wartender->SetVisibility(false);
	Licht->SetVisibility(false);

	if (GEngine && GEngine->GameViewport)
	{
		SAssignNew(Anzeige, SAnzeige);
		GEngine->GameViewport->AddViewportWidgetContent(Anzeige.ToSharedRef(), 10);
	}
	if (!LadeDaten())
	{
		Meldung = TEXT("Content/Daten fehlt. Bitte zuerst aufbau.py laufen lassen.");
		SetActorTickEnabled(false);
	}
	Zeige();
}

void AMission::EndPlay(const EEndPlayReason::Type Grund)
{
	if (Anzeige.IsValid() && GEngine && GEngine->GameViewport)
	{
		GEngine->GameViewport->RemoveViewportWidgetContent(Anzeige.ToSharedRef());
	}
	Anzeige.Reset();
	Super::EndPlay(Grund);
}

bool AMission::LadeDaten()
{
	const TSharedPtr<FJsonObject> Orte = LiesJson(TEXT("orte.json"));
	const TSharedPtr<FJsonObject> Alle = LiesJson(TEXT("missions.json"));
	if (!Orte.IsValid() || !Alle.IsValid())
	{
		return false;
	}
	Mama = AlsVektor(Orte->GetArrayField(TEXT("mama")));
	for (const TSharedPtr<FJsonValue>& P : Orte->GetArrayField(TEXT("halte")))
	{
		Halte.Add(AlsVektor(P->AsArray()));
	}
	const TArray<TSharedPtr<FJsonValue>>& Liste = Alle->GetArrayField(TEXT("missions"));
	if (Liste.Num() == 0 || Halte.Num() < 2)
	{
		return false;
	}
	const TSharedPtr<FJsonObject> M = Liste[0]->AsObject();
	Lohn = static_cast<int32>(M->GetNumberField(TEXT("reward")));
	int32 Nr = 0;
	for (const TSharedPtr<FJsonValue>& W : M->GetArrayField(TEXT("steps")))
	{
		const TSharedPtr<FJsonObject> S = W->AsObject();
		FZiel Z;
		Z.Art = S->GetStringField(TEXT("type"));
		if (Z.Art == TEXT("ride"))
		{
			Z.Zahl = static_cast<int32>(S->GetNumberField(TEXT("value")));
		}
		Z.Text = FString::Printf(TEXT("m.%s.goal%d"), *M->GetStringField(TEXT("id")), ++Nr);
		Ziele.Add(Z);
	}
	return Ziele.Num() > 0;
}

bool AMission::LadeSprache(const FString& Kuerzel)
{
	const TSharedPtr<FJsonObject> T = LiesJson(FString::Printf(TEXT("texte_%s.json"), *Kuerzel));
	const TSharedPtr<FJsonObject> E = LiesJson(FString::Printf(TEXT("spiel_%s.json"), *Kuerzel));
	if (!T.IsValid() || !E.IsValid())
	{
		return false;
	}
	Texte.Empty();
	for (const TSharedPtr<FJsonObject>& O : { T, E })
	{
		for (const auto& Paar : O->Values)
		{
			FString Wert;
			if (Paar.Value.IsValid() && Paar.Value->TryGetString(Wert))
			{
				Texte.Add(FString(*Paar.Key), Wert);
			}
		}
	}
	return true;
}

FString AMission::Text(const FString& Schluessel) const
{
	const FString* T = Texte.Find(Schluessel);
	return T ? *T : Schluessel;
}

void AMission::SetzePunkt(bool bAbsetzen)
{
	const FVector Hier = Tuktuk ? Tuktuk->GetActorLocation() : FVector::ZeroVector;
	const float Mindestens = bAbsetzen ? 5500.f : 2500.f;
	FVector Bester = Halte[0];
	float Weit = -1.f;
	for (int32 i = 0; i < 40; ++i)
	{
		const FVector& K = Halte[Zufall.RandRange(0, Halte.Num() - 1)];
		const float D = static_cast<float>(FVector::Dist2D(K, Hier));
		if (D > Mindestens)
		{
			Bester = K;
			break;
		}
		if (D > Weit)
		{
			Weit = D;
			Bester = K;
		}
	}
	Punkt = Bester;
	SetActorLocation(Punkt);
	SetActorRotation(FRotator(0.f, static_cast<float>((Hier - Punkt).Rotation().Yaw), 0.f));
	Wartender->SetVisibility(!bAbsetzen);
	Licht->SetVisibility(true);
}

void AMission::NeuesZiel()
{
	Geschafft = 0;
	bFahrgast = false;
	if (Schritt >= Ziele.Num())
	{
		bFertig = true;
		Geld += Lohn;
		Wartender->SetVisibility(false);
		Licht->SetVisibility(false);
		return;
	}
	if (Ziele[Schritt].Art == TEXT("talk"))
	{
		Punkt = Mama;
		SetActorLocation(Punkt);
		Wartender->SetVisibility(false);
		Licht->SetVisibility(true);
	}
	else
	{
		SetzePunkt(false);
	}
}

void AMission::Zeige()
{
	if (!Anzeige.IsValid())
	{
		return;
	}
	if (!bSprache)
	{
		Anzeige->Setze(TEXT("الإسكندرية   ·   ALEXANDRIA"), TEXT("1  العربية        2  English        3  Deutsch"), Meldung, TEXT(""), TEXT(""));
		return;
	}
	FString Ziel;
	if (bFertig)
	{
		Ziel = Text(TEXT("spiel.fertig"));
	}
	else if (Ziele.IsValidIndex(Schritt))
	{
		Ziel = Text(Ziele[Schritt].Text);
		if (Ziele[Schritt].Art == TEXT("ride"))
		{
			Ziel += FString::Printf(TEXT("\n%s  (%d/%d)"), *Text(bFahrgast ? TEXT("spiel.absetzen") : TEXT("spiel.abholen")), Geschafft, Ziele[Schritt].Zahl);
		}
		if (Tuktuk)
		{
			Ziel += FString::Printf(TEXT("\n%d m"), FMath::RoundToInt32(FVector::Dist2D(Punkt, Tuktuk->GetActorLocation()) / 100.0));
		}
	}
	const float Kmh = Tuktuk ? FMath::Abs(Tuktuk->Tempo) * 0.036f : 0.f;
	Anzeige->Setze(Text(TEXT("m.tuktuk.title")), Ziel, Meldezeit > 0.f ? Meldung : FString(), FString::Printf(TEXT("%d %s"), Geld, *Text(TEXT("spiel.waehrung"))), FString::Printf(TEXT("%d km/h"), FMath::RoundToInt32(Kmh)));
}

void AMission::Tick(float Dt)
{
	Super::Tick(Dt);
	APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (!PC)
	{
		return;
	}
	if (!Tuktuk)
	{
		Tuktuk = Cast<ATuktuk>(PC->GetPawn());
	}

	if (!bSprache)
	{
		const TCHAR* Wahl = PC->IsInputKeyDown(EKeys::One) ? TEXT("ar") : PC->IsInputKeyDown(EKeys::Two) ? TEXT("en") : PC->IsInputKeyDown(EKeys::Three) ? TEXT("de") : nullptr;
		if (Wahl && Tuktuk && LadeSprache(Wahl))
		{
			bSprache = true;
			Tuktuk->bFrei = true;
			Meldung = Text(TEXT("m.tuktuk.text")) + TEXT("\n") + Text(TEXT("spiel.tasten"));
			Meldezeit = 9.f;
			NeuesZiel();
		}
		Zeige();
		return;
	}

	Meldezeit = FMath::Max(0.f, Meldezeit - Dt);
	if (Tuktuk && !bFertig && Ziele.IsValidIndex(Schritt))
	{
		const bool bNah = FVector::Dist2D(Punkt, Tuktuk->GetActorLocation()) < 480.0;
		const bool bSteht = FMath::Abs(Tuktuk->Tempo) < 90.f;
		const bool bDruck = PC->IsInputKeyDown(EKeys::E) || PC->IsInputKeyDown(EKeys::Gamepad_FaceButton_Left);
		if (bNah && !bSteht && Meldezeit <= 0.f)
		{
			Meldung = Text(TEXT("spiel.halten"));
			Meldezeit = 0.3f;
		}
		if (Ziele[Schritt].Art == TEXT("talk"))
		{
			if (bNah && bSteht && Meldezeit <= 0.f)
			{
				Meldung = Text(TEXT("spiel.reden"));
				Meldezeit = 0.3f;
			}
			if (bNah && bSteht && bDruck && !bTaste)
			{
				Meldung = Text(TEXT("who.mama")) + TEXT(": ") + Text(TEXT("m.tuktuk.line"));
				Meldezeit = 6.f;
				++Schritt;
				NeuesZiel();
			}
		}
		else if (bNah && bSteht)
		{
			if (!bFahrgast)
			{
				bFahrgast = true;
				Tuktuk->ZeigeFahrgast(true);
				Meldung = Text(FString::Printf(TEXT("spiel.gast%d"), Zufall.RandRange(1, 5)));
				Meldezeit = 5.f;
				SetzePunkt(true);
			}
			else
			{
				bFahrgast = false;
				Tuktuk->ZeigeFahrgast(false);
				++Geschafft;
				if (Geschafft >= Ziele[Schritt].Zahl)
				{
					++Schritt;
					NeuesZiel();
				}
				else
				{
					SetzePunkt(false);
				}
			}
		}
		bTaste = bDruck;
	}
	Zeige();
}
