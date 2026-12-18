#include "StudioMode.h"
#include "FitHUD.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Animation/MorphTarget.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/RectLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/RectLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Modules/ModuleManager.h"
#include "UObject/ConstructorHelpers.h"

IMPLEMENT_PRIMARY_GAME_MODULE(FDefaultGameModuleImpl, FittingRoom, "VirtualFittingRoom");

AStudioMode::AStudioMode()
{
    DefaultPawnClass = nullptr;
    HUDClass=AFitHUD::StaticClass();
    PrimaryActorTick.bCanEverTick = true;
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Plane(TEXT("/Engine/BasicShapes/Plane.Plane"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Ball(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
    Panel = Plane.Object;
    Sphere = Ball.Object;
}

void AStudioMode::BeginPlay()
{
    Super::BeginPlay();
    APlayerController* PC = GetWorld()->GetFirstPlayerController();
    if (!PC || !Panel || !Sphere) return;
    auto Surface = [this](UStaticMesh* Mesh, FVector P, FRotator R, FVector Scale)
    {
        auto* Actor = GetWorld()->SpawnActor<AStaticMeshActor>(P,R);
        auto* Part = Actor->GetStaticMeshComponent();
        Part->SetMobility(EComponentMobility::Movable);
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Part->SetStaticMesh(Mesh);
        Part->SetWorldScale3D(Scale);
    };
    Surface(Panel,FVector(0,0,0),FRotator::ZeroRotator,FVector(12,12,1));
    // Tangent sweep from floor into the rear wall. One Unreal unit is one cm.
    constexpr int32 Count = 48;
    for (int32 I=0; I<Count; ++I)
    {
        const double A=(I+.5)*HALF_PI/Count;
        Surface(Panel,FVector(300+100*sin(A),0,100-100*cos(A)),
                FRotator(FMath::RadiansToDegrees(A),0,0),FVector(.03275,12,1));
    }
    Surface(Panel,FVector(400,0,350),FRotator(90,0,0),FVector(5,12,1));
    // Light-response reference, outside the future body footprint.
    Avatar=NewObject<USkeletalMeshComponent>(this);
    Avatar->SetMobility(EComponentMobility::Movable);
    Avatar->RegisterComponent();
    Avatar->SetWorldLocationAndRotation(FVector::ZeroVector,FRotator(0,90,0));
    Avatar->SetSkeletalMesh(LoadObject<USkeletalMesh>(nullptr,TEXT("/Game/Avatar/Forma.Forma")));
    ApplyShape();
    auto Softbox = [this](FVector P,float Width,float Power)
    {
        auto* Light = GetWorld()->SpawnActor<ARectLight>(P,(FVector(0,0,110)-P).Rotation());
        auto* Rect = Light->FindComponentByClass<URectLightComponent>();
        Rect->SetMobility(EComponentMobility::Movable);
        Rect->SetSourceWidth(Width);
        Rect->SetSourceHeight(155);
        Rect->SetAttenuationRadius(900);
        Rect->SetIntensityUnits(ELightUnits::Lumens);
        Rect->SetIntensity(Power);
        Rect->SetCastShadows(true);
        Lights.Add(Rect);
    };
    Softbox(FVector(-175,-155,245),130,3100);
    Softbox(FVector(-160,185,170),180,1400);
    Softbox(FVector(145,85,225),55,2300);
    Lens = GetWorld()->SpawnActor<ACameraActor>(FVector(-325,0,91),FRotator::ZeroRotator);
    Lens->GetCameraComponent()->SetFieldOfView(62);
    Lens->GetCameraComponent()->bConstrainAspectRatio=false;
    PC->SetViewTarget(Lens);
    PC->SetInputMode(FInputModeGameOnly());
}

void AStudioMode::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    auto* PC=GetWorld()->GetFirstPlayerController();
    if (!PC || !Lens) return;
    auto Press=[PC](FKey Key){return PC->WasInputKeyJustPressed(Key);};
    if (!Running)
    {
        FitInput(PC);
        if (Press(EKeys::One)) { Height=91; Distance=325; Angle=0; }
        if (Press(EKeys::Two)) { Height=Body.actual[0]-10; Distance=62; Angle=0; }
        if (Press(EKeys::Three)) { Height=20; Distance=108; Angle=0; }
        if (Press(EKeys::L))
        {
            Warm=!Warm;
            Lights[0]->SetLightColor(Warm ? FLinearColor(1,.73f,.49f) : FLinearColor::White);
        }
        Angle=FMath::UnwindRadians(Angle+DeltaSeconds*(PC->IsInputKeyDown(EKeys::D)-PC->IsInputKeyDown(EKeys::A)));
        Distance=FMath::Clamp(Distance+DeltaSeconds*110*(PC->IsInputKeyDown(EKeys::S)-PC->IsInputKeyDown(EKeys::W)),40.f,350.f);
        if (Press(EKeys::B))
        {
            int32 X,Y;
            PC->GetViewportSize(X,Y);
            if (X!=1920 || Y!=1080) { UE_LOG(LogTemp,Warning,TEXT("Studio requires 1920x1080")); return; }
            Warm=false;
            Lights[0]->SetLightColor(FLinearColor::White);
            Start=Last=FPlatformTime::Seconds();
            Samples.Reset();
            Running=true;
        }
    }
    if (Running)
    {
        const double Now=FPlatformTime::Seconds();
        const double T=Now-Start;
        int32 X,Y;
        PC->GetViewportSize(X,Y);
        if (X!=1920 || Y!=1080) { Running=false; return; }
        const double Phase=T*2*PI/15;
        Angle=.65*sin(Phase);
        Height=124-33*cos(Phase);
        Distance=195+130*cos(Phase);
        if (Last-Start>=15) Samples.Add((Now-Last)*1000);
        Last=Now;
        if (T>=75) Finish();
    }
    const FVector Focus(0,0,Height);
    const FVector Pos=Focus-FVector(cos(Angle),sin(Angle),0)*Distance;
    Lens->SetActorLocationAndRotation(Pos,(Focus-Pos).Rotation());
}

void AStudioMode::Finish()
{
    Running=false;
    const int32 N=Samples.Num();
    if (N<2) return;
    double Total=0;
    FString Rows=TEXT("frame_ms\n");
    for (double Ms:Samples) {Total+=Ms; Rows+=FString::Printf(TEXT("%.6f\n"),Ms);}
    Samples.Sort();
    const double Median=(Samples[(N-1)/2]+Samples[N/2])*.5;
    const FString Base=FPaths::ProjectSavedDir()/FGuid::NewGuid().ToString();
    if (!FFileHelper::SaveStringToFile(Rows,*(Base+TEXT(".csv"))))
    {
        UE_LOG(LogTemp,Error,TEXT("Cannot save studio samples"));
        return;
    }
    UE_LOG(LogTemp,Display,TEXT("Studio %s FPS %.2f median %.3f ms P99 %.3f ms"),*Base,N*1000./Total,Median,Samples[FMath::CeilToInt(.99*N)-1]);
}
