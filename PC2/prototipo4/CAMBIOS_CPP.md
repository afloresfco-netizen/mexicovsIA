# Cambios de C++ del prototipo (solo el codigo nuevo)

Aplicar a mano sobre la version actual de cada archivo y compilar una vez.

## Mundo/MMMundoSubsystem.h (seccion privada)
```cpp
	void TravelKeys();
	void TravelTo(int32 State);
	void RunPhotos(float DeltaTime); // -MMFotos: una captura por estado y se cierra
	bool bPhotos = false;
	int32 PhotoStep = 0;
	float PhotoTime = 0.0f;
```

## Mundo/MMMundoSubsystem.cpp
1. Includes: `../Player/MMHUD.h`, `../Player/MMRescate.h`, `InputCoreTypes.h`, `Components/SkeletalMeshComponent.h`.
2. `OnWorldBeginPlay`: `bPhotos = FParse::Param(FCommandLine::Get(), TEXT("MMFotos"));`
3. Al final de `StartPlayer`, despues de `bStarted = true;`: `PC->ClientSetHUD(AMMHUD::StaticClass());`
4. `Tick`, antes de `UpdateHighway`: `TravelKeys(); if (bPhotos && bStarted) { RunPhotos(DeltaTime); }`
5. Funciones nuevas:
```cpp
// prototipo 4 estados: 6 CDMX, 7 Edomex, 8 Puebla, 9 Veracruz (deja un coche listo al llegar)
void UMMMundoSubsystem::TravelKeys()
{
	const APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	const FKey Keys[] = {EKeys::Six, EKeys::Seven, EKeys::Eight, EKeys::Nine};
	for (int32 i = 0; PC && i < 4; ++i)
	{
		if (PC->WasInputKeyJustPressed(Keys[i]))
		{
			TravelTo(i);
		}
	}
}

void UMMMundoSubsystem::TravelTo(int32 State)
{
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	APawn* Pawn = PC ? PC->GetPawn() : nullptr;
	if (!Pawn)
	{
		return;
	}
	const float Dest[] = {40000.0f, 520000.0f, 2440000.0f, 3428000.0f}; // X en cm
	int32 Best = 0;
	for (int32 p = 1; p < Main.P.Num(); ++p)
	{
		if (FMath::Abs(Main.P[p].X - Dest[State]) < FMath::Abs(Main.P[Best].X - Dest[State]))
		{
			Best = p;
		}
	}
	FVector Forward;
	const FVector Spot = Main.At(Main.S[Best], 300.0f, 1, &Forward);
	const FRotator Facing(0.0f, Forward.Rotation().Yaw, 0.0f);
	AMMVehicle* Mine = Cast<AMMVehicle>(Pawn);
	if (UMMRescateSubsystem* Rescate = GetWorld()->GetSubsystem<UMMRescateSubsystem>())
	{
		Rescate->Olvidar(Pawn);
	}
	Pawn->SetActorLocationAndRotation(Spot + FVector(0, 0, Mine ? 150.0f : 160.0f), Facing, false, nullptr, ETeleportType::TeleportPhysics);
	if (Mine)
	{
		Mine->GetMesh()->SetPhysicsLinearVelocity(FVector::ZeroVector);
		Mine->GetMesh()->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
	}
	else
	{
		const FVector Side(-Forward.Y, Forward.X, 0.0f);
		const FVector At = Spot + Forward.GetSafeNormal2D() * 600.0f + Side.GetSafeNormal() * 300.0f;
		AMMCarProp::SpawnProp(GetWorld(), 0, FVector(At.X, At.Y, Spot.Z + 5.0f), Facing.Yaw);
	}
	PC->SetControlRotation(FRotator(-8.0f, Facing.Yaw, 0.0f));
	PlayerIndex = Best;
	UE_LOG(LogMMRuta, Display, TEXT("MMMUNDO viaje %d a (%s)"), State, *Spot.ToCompactString());
}

void UMMMundoSubsystem::RunPhotos(float DeltaTime)
{
	static const TCHAR* Names[] = {TEXT("juego_1_cdmx"), TEXT("juego_2_edomex"), TEXT("juego_3_puebla"), TEXT("juego_4_veracruz")};
	PhotoTime += DeltaTime;
	const int32 State = PhotoStep / 2;
	if (State >= 4)
	{
		if (PhotoTime > 5.0f)
		{
			FPlatformMisc::RequestExit(false);
		}
		return;
	}
	if (PhotoStep % 2 == 0 && PhotoTime > (State == 0 ? 60.0f : 4.0f))
	{
		TravelTo(State);
		++PhotoStep;
		PhotoTime = 0.0f;
	}
	else if (PhotoStep % 2 == 1 && PhotoTime > 20.0f)
	{
		const FString Path = FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() / TEXT("../_capturas/prototipo4/")) + Names[State] + TEXT(".png");
		FScreenshotRequest::RequestScreenshot(Path, true, false);
		++PhotoStep;
		PhotoTime = 0.0f;
	}
}
```

## Player/MMHUD.cpp (en DrawHUD, antes del bloque de F1)
```cpp
	// en que estado vas (limites por longitud real, escala 1:4)
	if (const APawn* Pawn = GetOwningPawn(); Pawn && GetWorld()->GetMapName().Contains(TEXT("MundoAbierto")))
	{
		const float Px = Pawn->GetActorLocation().X;
		const TCHAR* Estado = Px < 393700.0f ? TEXT("CIUDAD DE MÉXICO") : Px < 1365000.0f ? TEXT("ESTADO DE MÉXICO")
			: Px < 2930000.0f ? TEXT("PUEBLA") : TEXT("VERACRUZ");
		DrawRect(FLinearColor(0.0f, 0.0f, 0.0f, 0.55f), 16.0f * UI, 16.0f * UI, 360.0f * UI, 54.0f * UI);
		DrawText(Estado, FLinearColor::Yellow, 28.0f * UI, 20.0f * UI, GEngine->GetLargeFont(), 1.3f * UI);
		DrawText(TEXT("6 CDMX   7 Edomex   8 Puebla   9 Veracruz"), FLinearColor::White, 28.0f * UI, 48.0f * UI, GEngine->GetMediumFont(), 0.9f * UI);
	}
```

## Player/MMRescate.h (seccion publica)
Sin esto, viajar a una zona mas baja cuenta como caida y el rescate regresa al jugador.
```cpp
	void Olvidar(AActor* Actor) { Tracked.Remove(Actor); }
```

## 22 dic (segunda tanda): gente en las banquetas y puntos de foto
En `MMMundoSubsystem.h`: struct `FMMPeaton {TWeakObjectPtr<AActor> Actor; float S, Right, Speed; int32 Dir;}` antes de `FMMHighwayCar`; en la clase `void UpdatePeatones(float DeltaTime);` y `TArray<FMMPeaton> Peatones;`.
En `Tick`, despues de `TravelKeys();`: `if (bStarted) { UpdatePeatones(FMath::Min(DeltaTime, 0.1f)); }`
Includes: `Animation/SkeletalMeshActor.h`, `Animation/AnimSequence.h`, `Engine/SkeletalMesh.h`. Funcion nueva:

```cpp
// gente en las banquetas de las calles fuera del Centro y Polanco (esas traen la suya)
void UMMMundoSubsystem::UpdatePeatones(float DeltaTime)
{
	const APawn* Player = UGameplayStatics::GetPlayerPawn(this, 0);
	if (!Player || Main.P.Num() < 2)
	{
		return;
	}
	const FVector Here = Player->GetActorLocation();
	const float PlayerS = Main.S[PlayerIndex];

	for (int32 n = Peatones.Num() - 1; n >= 0; --n)
	{
		AActor* A = Peatones[n].Actor.Get();
		if (!A || FVector::Dist2D(A->GetActorLocation(), Here) > 13000.0f)
		{
			if (A)
			{
				A->Destroy();
			}
			Peatones.RemoveAtSwap(n);
		}
	}

	if (Peatones.Num() < 36)
	{
		FMMPeaton P;
		P.S = PlayerS + FMath::FRandRange(-6000.0f, 11000.0f);
		P.Right = (FMath::RandBool() ? 1.0f : -1.0f) * FMath::FRandRange(980.0f, 1150.0f);
		P.Dir = FMath::RandBool() ? 1 : -1;
		P.Speed = FMath::RandRange(0, 3) == 0 ? 0.0f : FMath::FRandRange(95.0f, 135.0f);
		int32 Kind = 0;
		const FVector Center = Main.At(P.S, 0.0f, 1, nullptr, &Kind);
		if (P.S > 500.0f && P.S < Main.Total() - 500.0f && Kind == 0 && !InBlock(Center, 3000.0f))
		{
			static const TCHAR* Names[] = {TEXT("Man1"), TEXT("Man2"), TEXT("Man3"), TEXT("Woman1"), TEXT("Woman2"), TEXT("Chacal"),
				TEXT("Montachoques"), TEXT("Gotica"), TEXT("Karen"), TEXT("Homeless"), TEXT("Marimbero")};
			// el marimbero solo sale en Veracruz
			const FString Name = Names[FMath::RandRange(0, Center.X > 2930000.0f ? 10 : 9)];
			const FString Dir = FString::Printf(TEXT("/Game/Characters/NPC/%s/"), *Name);
			USkeletalMesh* Mesh = LoadObject<USkeletalMesh>(nullptr, *(Dir + TEXT("SK_") + Name + TEXT(".SK_") + Name));
			const FString Clip = FString::Printf(TEXT("A_%s_%s"), *Name, P.Speed > 0.0f ? TEXT("Walk") : TEXT("Idle"));
			UAnimSequence* Anim = LoadObject<UAnimSequence>(nullptr, *(Dir + TEXT("Anims/") + Clip + TEXT(".") + Clip));
			FVector Spot = Main.At(P.S, P.Right, 1);
			FHitResult Hit;
			if (Mesh && Anim && GetWorld()->LineTraceSingleByChannel(Hit, Spot + FVector(0, 0, 150.0f), Spot - FVector(0, 0, 300.0f), ECC_Visibility))
			{
				ASkeletalMeshActor* Actor = GetWorld()->SpawnActor<ASkeletalMeshActor>(Hit.ImpactPoint, FRotator::ZeroRotator);
				if (Actor)
				{
					Actor->Tags.Add(WorldTag);
					USkeletalMeshComponent* Body = Actor->GetSkeletalMeshComponent();
					Body->SetMobility(EComponentMobility::Movable);
					Body->SetSkeletalMeshAsset(Mesh);
					Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
					Body->PlayAnimation(Anim, true);
					P.Actor = Actor;
					Peatones.Add(P);
				}
			}
		}
	}

	for (FMMPeaton& P : Peatones)
	{
		AActor* A = P.Actor.Get();
		if (!A)
		{
			continue;
		}
		P.S += P.Speed * P.Dir * DeltaTime;
		FVector Forward;
		const FVector Spot = Main.At(P.S, P.Right, 1, &Forward);
		const float Yaw = (Forward * float(P.Dir)).Rotation().Yaw - 90.0f; // la malla mira hacia +Y
		A->SetActorLocationAndRotation(FVector(Spot.X, Spot.Y, A->GetActorLocation().Z), FRotator(0.0f, Yaw, 0.0f));
	}
}

```
Fotos: `TravelTo` acepta 4 destinos mas (caseta 639500, gasolinera 1853200, tacos 169550, autopista 1100000, en cm de X), giro de camara `{0,0,0,0,0,48,72,0}` y `RunPhotos` hace 8 capturas.
