// MegaMod - experience when others kill nearby (stands in for BystanderXP, which has no version for game 1.1 that
// could be found: when something died nearby at another's hands, the hero got its kill experience as if he had
// landed the blow, scaled by a percentage; the player had 100 % within 50 m).
// This is an unofficial modification. It is not made, endorsed or supported by THQ Nordic.
//
// SOURCE: every character carries the experience its killer gets, the attribute
// AttributeSet_LevelProgression.XPKillOrDefeatBounty ("Experience points awarded to the character's killers",
// GAS/GASCharacterStateMixins.as); the game pays it in native code, no script names the killer. The mod's world
// subsystem hears every death (HandleCharacterDied). So: at a death within the distance, the hero's experience of
// about a second before is kept; two seconds later, if it rose by less than the bounty, the hero did not get the
// kill and is given the share with the game's GiveExperience (the xp module then multiplies it like any gain).
// Several deaths at once: what this part gave is counted out of the others' rise (with the xp multiplier).
// Never: the hero's own death; a bounty of 0; right after a load (no earlier value yet).

struct FMegaBystanderDeath
{
	float Bounty = 0.0f;
	float Base = 0.0f;        // the hero's experience about a second before the death
	float CheckAt = 0.0f;
	FString Name;
}

class UMegaBystander : UGothicModExt_WorldSubsystem
{
	const float LOOK_SECONDS = 0.25f;
	const float WAIT_SECONDS = 2.0f;
	const int SAMPLES = 4;

	TArray<float> Samples;    // the hero's experience at the last looks, oldest first
	TArray<FMegaBystanderDeath> Pending;
	FTimerHandle Timer;

	UFUNCTION(BlueprintOverride)
	void HandleReadyForPlay()
	{
		Samples.Empty();
		Pending.Empty();
		Timer = System::SetTimer(this, n"Look", LOOK_SECONDS, true);
	}

	UFUNCTION(BlueprintOverride)
	void HandleCharacterDied(AGothicCharacterState Dead)
	{
		const UMegaSettings_Extras S = UMegaSettings_Extras.DefaultObject;
		AGothicPlayerState Hero = Mega::Player();
		if (!Mega::On(S.BystanderEnabled) || !IsValid(Hero) || !IsValid(Dead) || Dead == Hero || Samples.Num() == 0)
			return;
		float Bounty = Dead.GetXPKillOrDefeatBountyAttribute();
		if (Bounty <= 0.0f)
			return;
		APawn Pawn = Gameplay::GetPlayerPawn(0);
		if (!IsValid(Pawn))
			return;
		float Metres = (Pawn.ActorLocation - Dead.GetCharacterLocation()).Size() / 100.0f;
		if (Metres > Mega::Int(S.BystanderMeters))
			return;
		FMegaBystanderDeath Death;
		Death.Bounty = Bounty;
		Death.Base = Samples[0];
		Death.CheckAt = World.TimeSeconds + WAIT_SECONDS;
		Death.Name = Dead.GetCharacterUniqueName().ToString();
		Pending.Add(Death);
	}

	UFUNCTION()
	void Look()
	{
		AGothicPlayerState Hero = Mega::Player();
		if (!IsValid(Hero))
			return;
		float Now = Hero.GetExperienceAttribute();
		Samples.Add(Now);
		while (Samples.Num() > SAMPLES)
			Samples.RemoveAt(0);
		if (Pending.Num() == 0)
			return;

		const UMegaSettings_Extras S = UMegaSettings_Extras.DefaultObject;
		// first decide every death that is due, then give (a gift must not count as the hero's own kill)
		TArray<FMegaBystanderDeath> Due;
		for (int i = Pending.Num() - 1; i >= 0; i--)
		{
			if (World.TimeSeconds < Pending[i].CheckAt)
				continue;
			Due.Add(Pending[i]);
			Pending.RemoveAt(i);
		}
		for (FMegaBystanderDeath Death : Due)
		{
			float Rise = Now - Death.Base;
			if (Rise >= Death.Bounty - 0.5f)
			{
				Mega::Say("bystander", f"{Death.Name}: the hero got the kill's {Death.Bounty} himself");
				continue;
			}
			int Give = Math::RoundToInt(Death.Bounty * Mega::Int(S.BystanderPercent) / 100.0f);
			if (Give <= 0)
				continue;
			Hero.GiveExperience(Give);
			float Credit = Give * XpFactor(Give);
			for (int i = 0; i < Pending.Num(); i++)
				Pending[i].Base += Credit;
			Mega::Say("bystander", f"{Death.Name} killed by another: {Give} of {Death.Bounty} given");
			if (Mega::On(S.BystanderNote))
				Mega::Note("bystander", f"+{Give} experience (a kill nearby)");
		}
	}

	// what the xp module will make of a gain (it adds the extra part itself)
	float XpFactor(int Gain)
	{
		const UMegaSettings_Xp X = UMegaSettings_Xp.DefaultObject;
		if (!Mega::On(X.Enabled))
			return 1.0f;
		int LargeFrom = Mega::Int(X.LargeGainFrom);
		float Factor = (LargeFrom > 0 && Gain >= LargeFrom) ? Mega::Num(X.LargeGainMultiplier) : Mega::Num(X.Multiplier);
		return Math::Max(1.0f, Factor);
	}
}
