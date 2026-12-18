#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "StudioMode.generated.h"

class ACameraActor;
class URectLightComponent;

UCLASS()
class AStudioMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    AStudioMode();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
private:
    UPROPERTY() TObjectPtr<ACameraActor> Lens;
    UPROPERTY() TArray<TObjectPtr<URectLightComponent>> Lights;
    UPROPERTY() TObjectPtr<UStaticMesh> Panel;
    UPROPERTY() TObjectPtr<UStaticMesh> Sphere;
    float Angle = 0, Distance = 325, Height = 91;
    bool Warm = false, Running = false;
    double Start = 0, Last = 0;
    TArray<double> Samples;
    void Finish();
};
