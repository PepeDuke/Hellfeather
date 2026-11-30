Issues found during testing:
[x] nameplates have delay while moving (thay move frame later?)  -- labels were snapping to the coarse UI grid; they now carry a sub-UI-pixel screen shift (QuaxelUi.OverlayShift) and follow smoothly
[x] nameplates are above the voxel UI, maybe have cutom pass for UI?  -- labels under the voxel action bar/globes now hide behind them (HudMask.dk) instead of a separate pass
[x] maybe have prebaked enviroment animation for proprs, for example dead threes swaing in the wind or  standalone flags moving a bit, maybe reeds  -- dead trees, reeds, banners, Cuff banners and the blossom tree sway: baked bend frames played by the terrain (Sway.dk, QuaxelTerrain.AnimateProp)
[x] around orra's hospice we have some props, not ure what thay are there are ravens sitting on them that should be regenerated using the house recepie  -- FeatherShrine and Gibbet rebuilt as kit recipes in Tools/Models/road.py; ravens still land on their tops
[x] ok so we have the quest dead woman's reason whitch matthew gives you, we need to lock the rune tab until you get the mark the idea is you still start with the cleave rune, but you can't add to or see the rune window only after we unlock it. and matthew should give you rune as reward he should give you a choice like out of the 3 we have now cleave, dash or war cry.  -- rune board sealed until the Tithe-mark; Matthew offers Cleave, Dash or War Cry with the silver
[x] do options get saved somwhere?  we want to save them outside of the caracter saves  -- yes, Saves/options.json, apart from characters; now also saved on every change, not only on closing
[x] belt pokets are not writen in the shop tooltips
[x] black honey needs it's own pixel are item icons  -- own picture (dark jar, black drips; seed 21). convert.py gained a per-item "line" so black art is not taken for outline
[x] we should make the water insomwa  -- read as 'animate the water somehow': glints flash and drift on water near her (Water.dk)
[x] when we swap belt fo equped belt it should keep the potions (if possible)
[x] raven portal rim looks bit flat  -- rim is now rounded in section with feather tufts and a lit inner lip
[x] sparks in iunder croft should actually fly and maybe do aoe wave of blue lighting enery demage attack., maybe also make it big bigger.  -- Silver Sparks hover, circle her and release a blue lightning nova; bigger and tougher
[x] undercorft enemies should be bit more difficult  -- Bearers, Brood Drakes, Wardens and Sparks buffed, bigger spark groups
[x] severing the ring on the pedistal should have some big magic explosion effect  -- flash, light column, shockwave and lingering motes, with a knock-back
[x] marra should have dedicated boss room that has bit more space, maybe she has bird throne there, egs so there it bit more space to put the child and the peddistal not that close to each other.  -- Mardra's hall: widened deepest clearing with a bird throne, pedestal and child far apart
[x] the NPC portal to Hobb's mill does not have open animtion
[x] if you save in act 2, you load in act 1, you should load into act that you saved in last.
[~] manny suffed act 2 model  -- StakePalisade, RoadsideShrine, DryingRack, Jetty and PilgrimCampRoadside are now recipes; the other Act II hulls are still puffy
[x] path finding is super simple, use A* for path finding but not the full iterations/wights use more performat version  -- weighted, capped A* on a coarse grid when the straight line is blocked (Pathing.dk)
[x] sound/music volume need to be more granular   -- 5% steps, shown as percent




Runes idas: (all already in the game: categories, combo rhythm/stacks, and every rune below)
	[x] runs have to say what catergory thay belong to.
	[x] so we want to make internal category for the abilies
		the idea we have aqualiry like war cry and dash and spammy like cleave
		for the spammy we want to have like 3 rchange or rythm like we 
		do 3 normal attack and the one more powerfully. 
		it restes ofater short while it is knada combo style.
		we could also do each norml combo build up builds up combo stack and if we do diffrent abilty in the same catergory it uses the combo stacks for buff

	warrior syle:
	[x] thrust: lunge forward hits enemies in line and small aoe on end impact
	[x] Shild wall: (mast have shild to use) creats a directional shild bubble with its own helth that blocks attacks and projectiles (use voxels and it's own node)

	Necormancer syle:
	[x] Summon Skeleton (max 1 per rune): summons version of the mob as skeleton (we need special skeleton mesh for unique skeleton), revaving a rare/blue/unique creats normal with samll buff based on the specific corps
	[x] Summon crows (max 1 with first rune and then 1 per 2 runes, you need 1 fether to summon it): summons flying crows that attacks from time to time (thay can't die but if taken too much demage that fly away and return back after while, thay dies if thay fly away 3 times)
	[x] crow strike (add more power if depending how many crows we have active): if we have crows force them to also trigger attack on attacked enemy + we have small Aoe where fethers explode.
	[x] crows feed (uses 2 fethers): throws fethers in lrge aoe, enemies in area are slowd and have degen debuff, and this debuff adds demage if crow attacks the target

	sorcerer style:
	[x] fire ball: single fire projectal that hits with fire on impact
	[x] flame wave: a ring extending from the caster in a circle, leves behind burning ground fire effect (it has small degen for enemies standing on it, but fire spells casted on it have small demage buff)
	[x] after burn: a blue fire envelopes the caster for peroid of time degening the caster helth, but also fire sells casted by the caster now apply burning debuff and have small demage buff.



























  



