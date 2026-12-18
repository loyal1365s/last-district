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
const TCHAR* Keys[]={TEXT("Masculine"),TEXT("Maturity"),TEXT("MassUp"),TEXT("MassDown"),TEXT("Athletic"),TEXT("Belly"),TEXT("Reach"),TEXT("Inseam"),TEXT("Stature"),TEXT("Breadth"),TEXT("Bust"),TEXT("Midriff"),TEXT("Pelvis"),TEXT("UpperLeg"),TEXT("Calf"),TEXT("UpperArm")};

}

void AStudioMode::ApplyShape()
{
    Ready=false;
    if (!Body.solve()) { Status=TEXT("range"); return; }
    auto* Mesh=Avatar->GetSkeletalMeshAsset();
    if (!Mesh) { Status=TEXT("missing"); return; }
    for(int i=0;i<16;++i)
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
        if(!Found){Status=TEXT("target");return;}
    }
    Ready=true;
    Status=Body.residual>.5 ? TEXT("limited") : TEXT("estimated");
}

void AStudioMode::FitInput(APlayerController* PC)
{
    auto Tap=[PC](FKey K){return PC->WasInputKeyJustPressed(K);};
    if(Tap(EKeys::Up))Selected=(Selected+14)%15;
    if(Tap(EKeys::Down))Selected=(Selected+1)%15;
    const int Step=int(Tap(EKeys::Right))-int(Tap(EKeys::Left));
    auto& Value=Body.input[Selected];
    if(Step)
    {
        if(Selected>=7 && Selected<13 && Value==0)Value=Body.actual[Selected-7];
        const double Unit=Selected>=7 && Selected<13?.5:(Selected==1||Selected==2?1.:.05);
        Value=FMath::Clamp(Value+Step*Unit,FormaFit::Low[Selected],FormaFit::High[Selected]);
        ApplyShape();
    }
    if(Tap(EKeys::Delete)&&Selected>=7 && Selected<13){Value=0;ApplyShape();}
    if(Tap(EKeys::R)){Body=FormaFit::Model{};ApplyShape();}
    const FString File=FPaths::ProjectSavedDir()/TEXT("Forma-v2.txt");
    if(Tap(EKeys::F5)&&Ready)
    {
        FString Data=TEXT("Forma2");
        for(double V:Body.input)Data+=FString::Printf(TEXT("|%.8f"),V);
        Status=FFileHelper::SaveStringToFile(Data,*File)?TEXT("saved"):TEXT("failed");
    }
    if(Tap(EKeys::F9))
    {
        FString Data;
        TArray<FString> Fields;
        FormaFit::Model Next;
        Status=TEXT("invalid");
        const bool Legacy=!FPaths::FileExists(File);
        const FString SourcePath=Legacy ? (FPaths::ProjectSavedDir()/TEXT("Forma-v1.txt")) : File;
        const int Count=Legacy ? 13 : 15;
        if(!FFileHelper::LoadFileToString(Data,*SourcePath) ||
           Data.ParseIntoArray(Fields,TEXT("|"),false)!=Count+1 ||
           Fields[0]!=(Legacy ? TEXT("Forma1") : TEXT("Forma2")))return;
        for(int i=0;i<Count;i++)if(!LexTryParseString(Next.input[i],*Fields[i+1]))return;
        if(Next.solve()){Body=Next;ApplyShape();}
    }
}

#include "Engine/GameViewportClient.h"
#include "Widgets/Text/STextBlock.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/SBoxPanel.h"
#include "Styling/CoreStyle.h"

void AFitHUD::LoadLanguage()
{
    Words.Reset();
    TArray<FString> Lines;
    FFileHelper::LoadFileToStringArray(Lines,*(FPaths::ProjectContentDir()/TEXT("Locale")/(Languages[Current]+TEXT(".txt"))));
    for(const FString& Row:Lines){
        FString K,V;
        if(Row.Split(TEXT("="),&K,&V))Words.Add(K,V);
    }
    Previous.Empty();
}

void AFitHUD::EndPlay(const EEndPlayReason::Type Reason)
{
    if(Panel && GetWorld()->GetGameViewport())GetWorld()->GetGameViewport()->RemoveViewportWidgetContent(Panel.ToSharedRef());
    Panel.Reset();
    Super::EndPlay(Reason);
}

void AFitHUD::DrawHUD()
{
    Super::DrawHUD();
    auto* Mode=GetWorld()->GetAuthGameMode<AStudioMode>();
    auto* View=GetWorld()->GetGameViewport();
    if(!Mode||!View||!PlayerOwner)return;
    const FString Dir=FPaths::ProjectContentDir()/TEXT("Locale");
    const FString Pref=FPaths::ProjectSavedDir()/TEXT("language.txt");
    if(Languages.IsEmpty()){
        FFileHelper::LoadFileToStringArray(Languages,*(Dir/TEXT("languages.txt")));
        Languages.Remove(TEXT(""));
        if(Languages.IsEmpty())return;
        FString Code;
        FFileHelper::LoadFileToString(Code,*Pref);
        Current=FMath::Max(0,Languages.IndexOfByKey(Code));
        LoadLanguage();
    }
    if(PlayerOwner->WasInputKeyJustPressed(EKeys::F2)){
        Current=(Current+1)%Languages.Num();
        LoadLanguage();
        FFileHelper::SaveStringToFile(Languages[Current],*Pref);
    }
    const auto& M=Mode->Body;
    FString State=Mode->Status+FString::FromInt(Mode->Selected);
    for(double V:M.input)State+=FString::Printf(TEXT("|%.6f"),V);
    if(State==Previous)return;
    Previous=State;
    if(Panel)View->RemoveViewportWidgetContent(Panel.ToSharedRef());
    const bool RTL=Words.FindRef(TEXT("direction"))==TEXT("rtl");
    auto T=[this](const FString& K){return Words.FindRef(K);};
    auto Number=[&](double V,int Digits){
        FString N=FString::Printf(TEXT("%.*f"),Digits,V);
        const FString Set=T(TEXT("digits"));
        for(int i=0;i<N.Len();i++)if(N[i]>='0'&&N[i]<='9'&&Set.Len()==10)N[i]=Set[N[i]-'0'];
        return FString(TEXT("\u2066"))+N.Replace(TEXT("."),*T(TEXT("decimal")))+TEXT("\u2069");
    };
    const FSlateFontInfo Font(Dir/TEXT("Vazirmatn.ttf"),13);
    auto Box=SNew(SVerticalBox);
    auto Row=[&](FString Label,FString Value,bool Highlight){
        auto Cell=[&](const FString& S,bool Right){
            return SNew(STextBlock).Font(Font).Text(FText::FromString(S))
                .TextShapingMethod(ETextShapingMethod::FullShaping)
                .TextFlowDirection(RTL?ETextFlowDirection::RightToLeft:ETextFlowDirection::LeftToRight)
                .Justification(Right?ETextJustify::Right:ETextJustify::Left)
                .ColorAndOpacity(Highlight?FLinearColor(.3f,.94f,.76f):FLinearColor::White);
        };
        auto Strip=SNew(SHorizontalBox);
        if(RTL&&!Value.IsEmpty())Strip->AddSlot().AutoWidth()[Cell(Value,false)];
        Strip->AddSlot().FillWidth(1).Padding(8,1)[Cell(Label,RTL)];
        if(!RTL&&!Value.IsEmpty())Strip->AddSlot().AutoWidth()[Cell(Value,true)];
        Box->AddSlot().AutoHeight().Padding(4,1)[Strip];
    };
    Row(T(TEXT("title")),T(TEXT("name")),true);
    for(int i=0;i<15;i++){
        const bool Tape=i>=7&&i<13;
        FString V=Tape&&M.input[i]==0?T(TEXT("auto")):Number(M.input[i],Tape?1:2);
        if(Tape)V+=TEXT(" / ")+Number(M.actual[i-7],1)+TEXT(" ")+T(TEXT("cm"));
        Row(T(FString::FromInt(i)),V,i==Mode->Selected);
    }
    Row(T(Mode->Status),Mode->Status==TEXT("limited")?Number(M.residual,1)+TEXT(" ")+T(TEXT("cm")):FString(),true);
    for(auto Key:{TEXT("edit"),TEXT("save"),TEXT("camera"),TEXT("language")})Row(T(Key),FString(),false);
    Panel=SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("NoBorder")).Padding(18)
        .HAlign(RTL?HAlign_Right:HAlign_Left).VAlign(VAlign_Top)
        [SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
        .BorderBackgroundColor(FLinearColor(.012f,.02f,.026f,.95f)).Padding(16)[Box]];
    View->AddViewportWidgetContent(Panel.ToSharedRef());
}
