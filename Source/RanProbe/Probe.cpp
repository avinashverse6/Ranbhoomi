#include "Probe.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Canvas.h"
#include "Engine/DirectionalLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PlayerStart.h"
#include "GameFramework/SpringArmComponent.h"
#include "UObject/ConstructorHelpers.h"

IMPLEMENT_PRIMARY_GAME_MODULE(FDefaultGameModuleImpl, RanProbe, "RanProbe");

AProbeMode::AProbeMode()
{
    DefaultPawnClass = AProbeRunner::StaticClass();
    HUDClass = AProbeHUD::StaticClass();
}

void AProbeMode::InitGame(const FString& Map, const FString& Options, FString& Error)
{
    Super::InitGame(Map, Options, Error);
    UWorld* World = GetWorld();
    UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
    auto Block = [World,Cube](FVector P, FVector S)
    {
        auto* Actor = World->SpawnActor<AStaticMeshActor>(P, FRotator::ZeroRotator);
        auto* Mesh = Actor->GetStaticMeshComponent();
        Mesh->SetMobility(EComponentMobility::Movable);
        Mesh->SetStaticMesh(Cube);
        Mesh->SetWorldScale3D(S);
        Mesh->SetCollisionProfileName(TEXT("BlockAll"));
        Mesh->SetCastShadow(false);
    };
    Block(FVector(0,0,-50), FVector(30,30,1));
    for (int Side : {-1,1})
    {
        Block(FVector(1450*Side,0,100), FVector(1,30,2));
        Block(FVector(0,1450*Side,100), FVector(30,1,2));
        Block(FVector(300,400*Side,120), FVector(2,3,2.4f));
    }
    World->SpawnActor<APlayerStart>(FVector(-750,0,110), FRotator::ZeroRotator);
    World->SpawnActor<ADirectionalLight>(FVector(0,0,500), FRotator(-55,30,0))
        ->GetRootComponent()->SetMobility(EComponentMobility::Movable);
}

AProbeRunner::AProbeRunner()
{
    PrimaryActorTick.bCanEverTick = true;
    bUseControllerRotationYaw = false;
    GetCharacterMovement()->bOrientRotationToMovement = true;
    GetCharacterMovement()->MaxWalkSpeed = 470;
    auto* Arm = CreateDefaultSubobject<USpringArmComponent>(TEXT("Orbit"));
    Arm->SetupAttachment(RootComponent);
    Arm->SetRelativeLocation(FVector(0,0,72));
    Arm->TargetArmLength = 360;
    Arm->bUsePawnControlRotation = true;
    auto* Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("View"));
    Camera->SetupAttachment(Arm, USpringArmComponent::SocketName);
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
    auto Part = [this](const TCHAR* Name, FVector P, FVector S)
    {
        auto* M = CreateDefaultSubobject<UStaticMeshComponent>(FName(Name));
        M->SetupAttachment(RootComponent);
        M->SetStaticMesh(Cube.Object);
        M->SetRelativeLocation(P);
        M->SetRelativeScale3D(S);
        M->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    };
    Part(TEXT("Body"), FVector(0,0,10), FVector(.34f,.51f,.78f));
    Part(TEXT("Head"), FVector(0,0,66), FVector(.32f,.32f,.32f));
    Part(TEXT("Left"), FVector(0,-15,-61), FVector(.23f,.20f,.63f));
    Part(TEXT("Right"), FVector(0,15,-61), FVector(.23f,.20f,.63f));
}

void AProbeRunner::Tick(float Seconds)
{
    Super::Tick(Seconds);
    auto* PC = Cast<APlayerController>(Controller);
    if (!PC || !PC->IsLocalController()) return;
    int32 W, H;
    PC->GetViewportSize(W,H);
    if (W <= 0 || H <= 0) return;
    FVector2D Move(0,0), Orbit(0,0);
    for (int32 I=0; I<10; ++I)
    {
        float X,Y;
        bool Down;
        PC->GetInputTouchState(static_cast<ETouchIndex::Type>(I),X,Y,Down);
        if (!Down)
        {
            if (I == Stick) Stick = -1;
            if (I == Look) Look = -1;
            continue;
        }
        FVector2D P(X,Y);
        if (I != Stick && I != Look)
        {
            if (X < W*.5f && Stick < 0) { Stick=I; Anchor=P; }
            if (X >= W*.5f && Look < 0) { Look=I; Previous=P; }
        }
        if (Stick == I) Move = (P-Anchor)/(H*.16f);
        if (Look == I) { Orbit=(P-Previous)*(165.f/W); Previous=P; }
    }
    Move.X += int(PC->IsInputKeyDown(EKeys::D))-int(PC->IsInputKeyDown(EKeys::A));
    Move.Y += int(PC->IsInputKeyDown(EKeys::S))-int(PC->IsInputKeyDown(EKeys::W));
    if (PC->IsInputKeyDown(EKeys::LeftMouseButton)) PC->GetInputMouseDelta(Orbit.X,Orbit.Y);
    FRotator R = PC->GetControlRotation();
    R.Yaw += Orbit.X;
    R.Pitch = FMath::Clamp(FRotator::NormalizeAxis(R.Pitch)-Orbit.Y,-58.f,-8.f);
    PC->SetControlRotation(R);
    const FVector Forward = FRotator(0,R.Yaw,0).Vector();
    const FVector Motion = Forward*(-Move.Y)+FVector::CrossProduct(FVector::UpVector,Forward)*Move.X;
    AddMovementInput(Motion.GetSafeNormal(), FMath::Min(Motion.Size(),1.f));
}

void AProbeHUD::DrawHUD()
{
    Super::DrawHUD();
    if (!Canvas) return;
    DrawRect(FLinearColor(0,0,0,.68f),0,0,Canvas->SizeX,38);
    DrawText(TEXT("RANBHOOMI   |   Left: move     Right: look"), FLinearColor::White,16,8);
}
