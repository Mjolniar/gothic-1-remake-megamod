// MegaMod - outlines on loot further away (stands in for FocusNearbyPickups, which has no version for game 1.1: it
// outlined every item lying in the world within its radius, F6 switched it).
// This is an unofficial modification. It is not made, endorsed or supported by THQ Nordic.
//
// The game outlines the item in focus itself: GA_TraceTarget_Item hands the item's UInteractiveComponent to the
// outline subsystem (UOutlineSubsystem.AddOutline / QueueRemoveOutline, stencil OutlineAction - SOURCE
// GAS/Abilities/TraceTarget/Derived/GA_TraceTarget_Item.as). Items lying in the world are AItemVisualWorld actors
// (SOURCE: the reference; also what FocusNearbyPickups' README says). Every 0.75 s, while the outlines are on, this
// part outlines every such item within the distance the same way, and takes the outline off items that are no longer
// in reach. Way 1 finds the items with the game's UNearbyActorsSubsystem (the class is registered for tracking first);
// way 2, when way 1 found nothing although items are there, with Gameplay::GetAllActorsOfClass. The log says which way
// is used. Whether the outline shows for items beyond the game's own highlight distance, and whether the game's
// option "outlines" must be on: UNKNOWN until a session. When the game's focus leaves an item, the game takes that
// item's outline off; the next look puts it back. Switching the outlines off can take the outline off the item in focus
// too, until the focus moves to another item.

class UMegaOutline : UScriptWorldSubsystem
{
	const float LOOK_SECONDS = 0.75f;

	bool Started = false;
	bool Active = false;          // the key's state
	float Waited = 0.0f;
	int Way = 0;                  // 0 not known yet, 1 nearby actors, 2 all actors
	TArray<UInteractiveComponent> Shown;

	UFUNCTION(BlueprintOverride)
	void Tick(float DeltaTime)
	{
		const UMegaSettings_Extras S = UMegaSettings_Extras.DefaultObject;
		if (!Started)
		{
			Active = Mega::On(S.OutlineAtStart);
			Started = true;
		}
		if (Mega::On(S.OutlineEnabled) && Mega::Pressed(Mega::Int(S.OutlineKey)))
		{
			Active = !Active;
			Mega::Note("outline", Active ? "Loot outlines on" : "Loot outlines off");
			Waited = LOOK_SECONDS;
		}
		if (!Mega::On(S.OutlineEnabled) || !Active)
		{
			if (Shown.Num() > 0)
				Clear();
			return;
		}
		Waited += DeltaTime;
		if (Waited < LOOK_SECONDS)
			return;
		Waited = 0.0f;
		Look(S);
	}

	void Look(const UMegaSettings_Extras S)
	{
		APawn Pawn = Gameplay::GetPlayerPawn(0);
		UOutlineSubsystem Outline = UOutlineSubsystem::Get();
		if (!IsValid(Pawn) || !IsValid(Outline))
			return;
		FVector Center = Pawn.ActorLocation;
		float Radius = Mega::Int(S.OutlineMeters) * 100.0f;
		bool Thick = Mega::On(S.OutlineThick);
		TArray<UInteractiveComponent> Now;
		TArray<AActor> Items = Find(Center, Radius);
		for (AActor Item : Items)
		{
			if (!IsValid(Item) || (Item.ActorLocation - Center).Size() > Radius)
				continue;
			UInteractiveComponent Part = Cast<UInteractiveComponent>(Item.GetComponentByClass(UInteractiveComponent::StaticClass()));
			if (!IsValid(Part))
				continue;
			Outline.AddOutline(Part, EStencilsUsage::OutlineAction, Thick);
			Now.Add(Part);
		}
		for (UInteractiveComponent Part : Shown)
		{
			if (IsValid(Part) && !Now.Contains(Part))
				Outline.QueueRemoveOutline(Part);
		}
		Shown = Now;
	}

	TArray<AActor> Find(FVector Center, float Radius)
	{
		if (Way != 2)
		{
			UNearbyActorsSubsystem Nearby = UNearbyActorsSubsystem::Get();
			if (IsValid(Nearby))
			{
				if (!Nearby.IsTrackingActorClass(AItemVisualWorld::StaticClass()))
					Nearby.TrackActorsOfClass(AItemVisualWorld::StaticClass());
				TArray<AActor> Found = Nearby.FindActorsOfClassInRadius(AItemVisualWorld::StaticClass(), Center, Radius);
				if (Found.Num() > 0)
				{
					if (Way != 1)
						Mega::Say("outline", "items found by the game's nearby-actors subsystem (way 1)");
					Way = 1;
					return Found;
				}
				if (Way == 1)
					return Found;        // way 1 worked before: nothing is near
			}
		}
		TArray<AActor> All;
		Gameplay::GetAllActorsOfClass(AItemVisualWorld::StaticClass(), All);
		if (Way != 2)
		{
			for (AActor Item : All)
			{
				if (IsValid(Item) && (Item.ActorLocation - Center).Size() <= Radius)
				{
					Mega::Say("outline", "the nearby-actors subsystem found nothing near; items found by a search of all actors (way 2)");
					Way = 2;
					break;
				}
			}
		}
		return All;
	}

	void Clear()
	{
		UOutlineSubsystem Outline = UOutlineSubsystem::Get();
		if (IsValid(Outline))
		{
			for (UInteractiveComponent Part : Shown)
			{
				if (IsValid(Part))
					Outline.QueueRemoveOutline(Part);
			}
		}
		Shown.Empty();
	}
}
