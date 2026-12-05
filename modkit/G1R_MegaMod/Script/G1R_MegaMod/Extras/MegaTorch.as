// MegaMod - torch key: one key draws the torch or puts it away (stands in for G1R_PutAwayTorchRedux, which has no
// version for game 1.1; its tap does the same, its hold-to-drop has no counterpart: the game's scripts have no call
// that drops an item from the hand).
// This is an unofficial modification. It is not made, endorsed or supported by THQ Nordic.
//
// The game's own calls (SOURCE: the ModKit reference of UInventoryComponent): TakeOutTorch "tries to find and take
// out a torch, does not wait for any animations", UnEquipItem "puts away the item the character is currently
// holding"; whether the torch is in the hand: the mixin HasDrawnTorch (GAS/GASCharacterMixins.as). How they look in
// the game (animation or not): UNKNOWN until a session.
// Never: while the hero is dead or defeated, talks, is part of a cutscene, rides or swims.

class UMegaTorch : UScriptWorldSubsystem
{
	bool SaidMissing = false;

	UFUNCTION(BlueprintOverride)
	void Tick(float DeltaTime)
	{
		const UMegaSettings_Extras S = UMegaSettings_Extras.DefaultObject;
		if (!Mega::On(S.TorchEnabled) || !Mega::Pressed(Mega::Int(S.TorchKey)))
			return;
		AGothicPlayerState Hero = Mega::Player();
		if (!IsValid(Hero))
			return;
		FString Why = NotNow(Hero);
		if (!Why.IsEmpty())
		{
			Mega::Say("torch", "key: not now (" + Why + ")");
			return;
		}
		AGothicCharacter Body = Hero.GetCharacter();
		UInventoryComponent Inventory = Hero.GetInventory();
		if (!IsValid(Body) || !IsValid(Inventory))
		{
			if (!SaidMissing)
				Mega::Say("torch", "the hero's body or inventory is not there: nothing done");
			SaidMissing = true;
			return;
		}
		if (Body.HasDrawnTorch())
		{
			Inventory.UnEquipItem();
			Mega::Say("torch", "put away (UnEquipItem)");
			return;
		}
		if (Inventory.TakeOutTorch())
			Mega::Say("torch", "drawn (TakeOutTorch)");
		else
			Mega::Note("torch", "No torch");
	}

	// "" when the key may act, else the reason (for the log)
	FString NotNow(AGothicPlayerState Hero)
	{
		if (Hero.HasGameplayTag(GameplayTag::State_Dead) || Hero.HasGameplayTag(GameplayTag::State_Defeated))
			return "down";
		if (Hero.HasGameplayTag(GameplayTag::State_Conversation))
			return "conversation";
		if (Hero.HasGameplayTag(GameplayTag::State_PartOfCinematic))
			return "cutscene";
		if (Hero.HasGameplayTag(GameplayTag::State_Mounted))
			return "riding";
		if (Hero.HasGameplayTag(GameplayTag::State_Swimming))
			return "swimming";
		return "";
	}
}
