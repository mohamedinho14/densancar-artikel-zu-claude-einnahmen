#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
#include "Tuktuk.generated.h"

class UBoxComponent;
class UStaticMeshComponent;
class USpringArmComponent;
class UCameraComponent;

/** Karims Tuktuk: einfache Arcade-Physik. Bodenabtastung an drei Raedern, Kippen in Kurven, Rutschen an Waenden. */
UCLASS()
class ALEXANDRIA_API ATuktuk : public APawn
{
	GENERATED_BODY()
public:
	ATuktuk();
	virtual void Tick(float DeltaSeconds) override;

	/** Tempo in cm/s, negativ = rueckwaerts */
	float Tempo = 0.f;
	/** false = Steuerung gesperrt (Sprachmenue) */
	bool bFrei = false;
	/** Sichtbarer Fahrgast auf der Rueckbank */
	void ZeigeFahrgast(bool bAn);

protected:
	virtual void BeginPlay() override;

	UPROPERTY(VisibleAnywhere) TObjectPtr<UBoxComponent> Kasten;
	UPROPERTY(VisibleAnywhere) TObjectPtr<USceneComponent> Aufbau;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Koerper;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Fahrer;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Fahrgast;
	UPROPERTY(VisibleAnywhere) TObjectPtr<USpringArmComponent> Arm;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UCameraComponent> Kamera;

	/** Hoechsttempo 45 km/h, wie ein echtes Tuktuk */
	UPROPERTY(EditAnywhere, Category = "Fahren") float MaxTempo = 1250.f;
	UPROPERTY(EditAnywhere, Category = "Fahren") float Beschleunigung = 420.f;
	UPROPERTY(EditAnywhere, Category = "Fahren") float Bremse = 1100.f;
	UPROPERTY(EditAnywhere, Category = "Fahren") float Radstand = 200.f;
	UPROPERTY(EditAnywhere, Category = "Fahren") float MaxLenkung = 34.f;

private:
	float Lenkung = 0.f;
	float Fall = 0.f;
	FVector2D Blick = FVector2D::ZeroVector;
	bool Boden(const FVector& Lokal, float& Hoehe) const;
};
