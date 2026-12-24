#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Mission.generated.h"

class ATuktuk;
class SAnzeige;
class UPointLightComponent;
class UStaticMeshComponent;

/** Ein Ziel aus missions.json */
struct FZiel
{
	FString Art;      // "talk" oder "ride"
	int32 Zahl = 1;   // Fahrgaeste
	FString Text;     // Schluessel in texte_*.json
};

/** Liest Mission 1 aus Content/Daten und fuehrt durch: Sprache waehlen, Umm Karim treffen, Fahrgaeste fahren, Geld bekommen. */
UCLASS()
class ALEXANDRIA_API AMission : public AActor
{
	GENERATED_BODY()
public:
	AMission();
	virtual void Tick(float DeltaSeconds) override;

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Wartender;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UPointLightComponent> Licht;
	UPROPERTY() TObjectPtr<ATuktuk> Tuktuk;

private:
	bool LadeDaten();
	bool LadeSprache(const FString& Kuerzel);
	FString Text(const FString& Schluessel) const;
	void NeuesZiel();
	void SetzePunkt(bool bAbsetzen);
	void Zeige();

	TSharedPtr<SAnzeige> Anzeige;
	TMap<FString, FString> Texte;
	TArray<FZiel> Ziele;
	TArray<FVector> Halte;
	FVector Mama = FVector::ZeroVector;
	FVector Punkt = FVector::ZeroVector;
	int32 Schritt = 0;
	int32 Geschafft = 0;
	int32 Geld = 0;
	int32 Lohn = 0;
	bool bSprache = false;
	bool bFahrgast = false;
	bool bFertig = false;
	bool bTaste = false;
	float Meldezeit = 0.f;
	FString Meldung;
	FRandomStream Zufall;
};
