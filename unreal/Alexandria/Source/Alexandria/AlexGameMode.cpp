#include "AlexGameMode.h"
#include "Engine/World.h"
#include "Mission.h"
#include "Tuktuk.h"

AAlexGameMode::AAlexGameMode()
{
	DefaultPawnClass = ATuktuk::StaticClass();
}

void AAlexGameMode::StartPlay()
{
	Super::StartPlay();
	GetWorld()->SpawnActor<AMission>();
}
