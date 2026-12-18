#pragma once
#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "FitHUD.generated.h"

UCLASS()
class AFitHUD : public AHUD
{
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
private:
    TSharedPtr<class SWidget> Panel;
    FString Previous;
    TArray<FString> Languages;
    TMap<FString,FString> Words;
    int32 Current=0;
    void LoadLanguage();
};
