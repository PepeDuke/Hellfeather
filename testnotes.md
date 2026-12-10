Issues found during testing:

[] we do not have any death screen. something simple "you died" resurrect back in town, this transition need loading screen.
[] the brinde ground should be special or ideally a kinda rised slitly in a bowlike.
[] can't shoot over water, what should stop only the player movement not the projectiles
[] dialogs should have highlighted kay words like orra's hospice.
[] dialog: "half now half after" does not make sense as the matthew does not pay you anything, we can make it so he actually pays you 100 coins now. also it should be better warding something like "i will pay you half now half after" 100 coins should have the reward screan so we know what we got
[] the crofts house prop does not look good, it need proper windows not orage rectangles, proper door, maybe more depth to the briks
[] major re-work: we need more robust system for the props in worls the issue is we are basicly adding props on top of the terrain isted thay should be par of teraing having same voxel size. so we generate terrain the we do a paste to the chunks. this need to be robust system, to prevent cliping but allow for fliage animations
[] lighting waypoint should make sound
[] major re-work: chunk should save the postions of enemies, physical body and items it should own them, we can hand them over to diffrent chunk thay move across the chunk border. the reson is that for example i teloport back old zone i was everthing including enemies is re-set we want reset on wrold reations
[] lets split item tooltip into base example "damage 2-5" this is base tooltip then some items have implicit modifier that should be on next line like "+3 cold to necro" it should be actually "+3 cold damage to necro runes", the pain is mainly the split, implicit modifier should have diffrent color, base modifier can be only one, so edda's quill needs also slplit as other unique bases. belts the same
[] selling magic, rare item should add some price based on the modifier on that item (i think this is a already the case basedd on rarity but we want on modifiers)
[] we need to re-work the terrain module generation so orra's hospice is more simple to fine like merge pont before continuing
[] way point do not need to say "here"
[] moth should sell runes as soon as you get the mark
[] valubles drop too much
[] we need tutorial event for edda after you turn in the fethers saying that you can talk to her in the future and trade with her for fethers,  again as all the other tutorial only once
[] in the millrace undercroft there should not be enemies spawning directly around the stairs
[] crow string should have shorter range from the palyer



Starting point:
	when creating a character not only we should be able, to choose origins, make sure we have actual icon button with a tooltip adiscription.
		origins:
			miner (now basicly warrior) - cleve
			scolar (magic user) - fire ball
			Raven Keeper (necormancer) - raven strike
			poacher (ranger) - Piercing Shot
		matt should also give reward runes based on the origins
		moth should have higher change to sell runes of the origins type



Tooltip refactor:
[] lets split item tooltip into base example "damage 2-5" this is base tooltip then some items have implicit modifier that should be on next line like "+3 cold to necro" it should be actually "+3 cold damage to necro runes", the pain is mainly the split, implicit modifier should have diffrent color, base modifier can be only one, so edda's quill needs also slplit as other unique bases. belts the same.
this should not be just the tool it ok the game data should be like this as well ok so we have base, implicit and modifieres tooltips are just representation of the data so there should not be any missmatch.
[] the data refactor as in before make switch or list pair or what ever that will link direct kay work to stat so the tooltips enable for the data and only the data and no BS, we can have additional flavor text but that should have separate field and bit grayed out color.
[] Rune bord, and shop should not have some scuffed window for tooltip it should be normally attached to the item when we hove over it like in invetory consolidate it into Global tooltip system and re-use it everywhere on all items.
[] make sure the tooltip if too close to the bottom of the screen is attached by the bottom-left of the pop-up window ( do not guess messure the size)
[] this tooltip system that takes all the information form real data should applly to runse as well


Rune System re-work:
	ok so we want to agment the current system with new runes support runes. ok this is larger re-work to the whole abilty system we want to be able this robust system to work based on tags, we add tags to specic runs ok like Fire, Cold, Projectile, melee and so on. the we want to have system that is able to Add/Remove modifications to the runes.
		support runes:
			simple first:
				added cold 1X1 - ads 3 cold neighbours 
				added fire 1X1 - ads 3 fire neighbours
				power cell 1x1 - add 10 power to neighbours
				power Conflux 1x1 - add 5 power to neighbours per diffrent category
				monion regeneration 1x2 [Minion tag] minion health regenerates by 0.5hp/s
				monion helth 1x1 [Minion tag] minion have 20 more health, scales with power of the neighbours rune
			agment support:
			    pull rune 2x2 - [projectal tag] projectal pulls targets to the projectile
			    fire explosion 2x1 - [fire tag] the skill explodes on impact with 5 unit AOE (sphere not squere) using 30% of the skill fire damage
			    cold snap 2x1 - [cold tag] the skill explosdes on impact with 6 unit AOE (sphere not squere) using 15% of the skill cold damage, the exlosion leaves on the ground snow effect that slows enmies 				 by 20% this should be done using de-buff and it should not stuck
			meta slots (this is special rune that can be opend - using right click in a window and it has it's own inventory):
				skill rune - 2x2 -> 4x4 slots - is able to hold only single active rune (same rune can be added mltiple time but no other active one), we add add support skills there also, and on the master 	rune bord it will result in -> rune of that skill and it should work with other runes on that bord as if it would be that skill normally but it already has the porwe and supports form the meta slots.






























  



