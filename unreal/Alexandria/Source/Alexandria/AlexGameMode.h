#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "AlexGameMode.generated.h"

UCLASS()
class ALEXANDRIA_API AAlexGameMode : public AGameModeBase
{
	GENERATED_BODY()
public:
	AAlexGameMode();
	virtual void StartPlay() override;
};
