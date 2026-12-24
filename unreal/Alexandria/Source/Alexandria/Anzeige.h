#pragma once
#include "CoreMinimal.h"
#include "Widgets/SCompoundWidget.h"

class STextBlock;

/** Bildschirmanzeige. Slate statt Canvas, weil nur Slate arabische Schrift richtig verbindet und von rechts nach links setzt. */
class SAnzeige : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(SAnzeige) {}
	SLATE_END_ARGS()

	void Construct(const FArguments& InArgs);
	void Setze(const FString& Titel, const FString& Ziel, const FString& Untertitel, const FString& Geld, const FString& Tempo);

private:
	TSharedPtr<STextBlock> TTitel, TZiel, TUnter, TGeld, TTempo;
};
