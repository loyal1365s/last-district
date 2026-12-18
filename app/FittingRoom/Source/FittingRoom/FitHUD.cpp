#include "FitHUD.h"
#include "StudioMode.h"
#include "Animation/MorphTarget.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/Canvas.h"
#include "GameFramework/PlayerController.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "InputCoreTypes.h"

namespace {
const TCHAR* Keys[]={TEXT("Masculine"),TEXT("Maturity"),TEXT("MassUp"),TEXT("MassDown"),TEXT("Athletic"),TEXT("Belly"),TEXT("Reach"),TEXT("Inseam"),TEXT("Stature"),TEXT("Breadth"),TEXT("Bust"),TEXT("Midriff"),TEXT("Pelvis"),TEXT("UpperLeg")};
const TCHAR* Labels[]={TEXT("Body profile F to M"),TEXT("Adult age"),TEXT("Weight prior kg"),TEXT("Athletic build"),TEXT("Abdomen"),TEXT("Arm length"),TEXT("Leg balance"),TEXT("Stature"),TEXT("Shoulder span"),TEXT("Chest"),TEXT("Waist"),TEXT("Hips"),TEXT("Thigh")};
}

void AStudioMode::ApplyShape()
{
    Ready=false;
    if (!Body.solve()) { Status=TEXT("Outside supported range"); return; }
    auto* Mesh=Avatar->GetSkeletalMeshAsset();
    if (!Mesh) { Status=TEXT("Import /Game/Avatar/Forma"); return; }
    for(int i=0;i<14;++i)
    {
        bool Found=false;
        for(const auto& Morph: Mesh->GetMorphTargets())
        {
            const FString Id=Morph->GetName();
            if(Id.Equals(Keys[i]) || Id.EndsWith(FString(TEXT("_"))+Keys[i]))
            {
                Avatar->SetMorphTarget(Morph->GetFName(),float(Body.weights[i]));
                Found=true;
                break;
            }
        }
        if(!Found){Status=FString(TEXT("Missing morph "))+Keys[i];return;}
    }
    Ready=true;
    Status=Body.residual>.5 ? FString::Printf(TEXT("Fit limited by %.1f cm"),Body.residual) : TEXT("Estimated surface measurements");
}

void AStudioMode::FitInput(APlayerController* PC)
{
    auto Tap=[PC](FKey K){return PC->WasInputKeyJustPressed(K);};
    if(Tap(EKeys::Up))Selected=(Selected+12)%13;
    if(Tap(EKeys::Down))Selected=(Selected+1)%13;
    const int Step=int(Tap(EKeys::Right))-int(Tap(EKeys::Left));
    auto& Value=Body.input[Selected];
    if(Step)
    {
        if(Selected>=7 && Value==0)Value=Body.actual[Selected-7];
        const double Unit=Selected>=7?.5:(Selected==1||Selected==2?1.:.05);
        Value=FMath::Clamp(Value+Step*Unit,FormaFit::Low[Selected],FormaFit::High[Selected]);
        ApplyShape();
    }
    if(Tap(EKeys::Delete)&&Selected>=7){Value=0;ApplyShape();}
    if(Tap(EKeys::R)){Body=FormaFit::Model{};ApplyShape();}
    const FString File=FPaths::ProjectSavedDir()/TEXT("Forma-v1.txt");
    if(Tap(EKeys::F5)&&Ready)
    {
        FString Data=TEXT("Forma1");
        for(double V:Body.input)Data+=FString::Printf(TEXT("|%.8f"),V);
        Status=FFileHelper::SaveStringToFile(Data,*File)?TEXT("Saved locally"):TEXT("Save failed");
    }
    if(Tap(EKeys::F9))
    {
        FString Data;
        TArray<FString> Fields;
        FormaFit::Model Next;
        Status=TEXT("No valid saved profile");
        if(!FFileHelper::LoadFileToString(Data,*File)||Data.ParseIntoArray(Fields,TEXT("|"),false)!=14||Fields[0]!=TEXT("Forma1"))return;
        for(int i=0;i<13;i++)if(!LexTryParseString(Next.input[i],*Fields[i+1]))return;
        if(Next.solve()){Body=Next;ApplyShape();}
    }
}

void AFitHUD::DrawHUD()
{
    Super::DrawHUD();
    auto* Mode=GetWorld()->GetAuthGameMode<AStudioMode>();
    if(!Mode||!Canvas)return;
    const auto& M=Mode->Body;
    const FLinearColor Ink(.84f,.86f,.87f), Mint(.34f,.94f,.79f);
    DrawRect(FLinearColor(.012f,.016f,.022f,.94f),22,26,342,526);
    DrawText(TEXT("FORMA    /    BODY"),Mint,42,46,nullptr,1.38f);
    for(int i=0;i<13;i++)
    {
        const float Y=94+28*i;
        if(i==Mode->Selected)DrawRect(FLinearColor(.06f,.16f,.16f),32,Y-5,320,25);
        DrawText(Labels[i],Ink,42,Y);
        const FString V=i<7?FString::Printf(TEXT("%.2f"),M.input[i]):
            FString::Printf(TEXT("%s / %.1f cm"),M.input[i]==0?TEXT("auto"):*FString::Printf(TEXT("%.1f"),M.input[i]),M.actual[i-7]);
        DrawText(V,Mint,211,Y);
    }
    DrawText(Mode->Status,Mode->Ready?Mint:FLinearColor::Yellow,42,465);
    DrawText(TEXT("Arrows edit    Del unlock    R reset"),Ink,42,493);
    DrawText(TEXT("F5 save   F9 load   A/D orbit   W/S zoom"),Ink,42,515);
}
