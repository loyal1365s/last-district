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
};
