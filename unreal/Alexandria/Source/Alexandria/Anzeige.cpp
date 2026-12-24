#include "Anzeige.h"
#include "Fonts/SlateFontInfo.h"
#include "Misc/Paths.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SOverlay.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Text/STextBlock.h"

void SAnzeige::Construct(const FArguments& InArgs)
{
	const FString Schrift = FPaths::ProjectContentDir() / TEXT("Daten/Cairo.ttf");
	auto Feld = [&Schrift](TSharedPtr<STextBlock>& Ziel, int32 Groesse, const FLinearColor& Farbe)
	{
		return SAssignNew(Ziel, STextBlock)
			.Font(FSlateFontInfo(Schrift, Groesse))
			.ColorAndOpacity(FSlateColor(Farbe))
			.ShadowOffset(FVector2D(2.0, 2.0))
			.ShadowColorAndOpacity(FLinearColor(0.f, 0.f, 0.f, 0.85f))
			.AutoWrapText(true)
			.Justification(ETextJustify::Center);
	};

	SetVisibility(EVisibility::HitTestInvisible);
	ChildSlot
	[
		SNew(SOverlay)
		+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Top).Padding(FMargin(0.f, 36.f))
		[
			SNew(SBox).MaxDesiredWidth(1100.f)
			[
				SNew(SVerticalBox)
				+ SVerticalBox::Slot().AutoHeight()[ Feld(TTitel, 34, FLinearColor(1.f, 0.78f, 0.2f)) ]
				+ SVerticalBox::Slot().AutoHeight()[ Feld(TZiel, 20, FLinearColor::White) ]
			]
		]
		+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(FMargin(0.f, 70.f))
		[
			SNew(SBox).MaxDesiredWidth(1200.f)[ Feld(TUnter, 24, FLinearColor::White) ]
		]
		+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Top).Padding(FMargin(0.f, 36.f, 44.f, 0.f))
		[
			Feld(TGeld, 30, FLinearColor(0.35f, 0.9f, 0.4f))
		]
		+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Bottom).Padding(FMargin(0.f, 0.f, 44.f, 36.f))
		[
			Feld(TTempo, 26, FLinearColor::White)
		]
	];
}

void SAnzeige::Setze(const FString& Titel, const FString& Ziel, const FString& Untertitel, const FString& Geld, const FString& Tempo)
{
	TTitel->SetText(FText::FromString(Titel));
	TZiel->SetText(FText::FromString(Ziel));
	TUnter->SetText(FText::FromString(Untertitel));
	TGeld->SetText(FText::FromString(Geld));
	TTempo->SetText(FText::FromString(Tempo));
}
