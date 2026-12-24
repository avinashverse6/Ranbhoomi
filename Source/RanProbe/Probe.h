#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "Probe.generated.h"

UCLASS()
class AProbeMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    AProbeMode();
    void InitGame(const FString& Map, const FString& Options, FString& Error) override;
};

UCLASS()
class AProbeRunner : public ACharacter
{
    GENERATED_BODY()
public:
    AProbeRunner();
    void Tick(float Seconds) override;
private:
    int32 Stick = -1, Look = -1;
    FVector2D Anchor = FVector2D::ZeroVector, Previous = FVector2D::ZeroVector;
};

UCLASS()
class AProbeHUD : public AHUD
{
    GENERATED_BODY()
public:
    void DrawHUD() override;
};
