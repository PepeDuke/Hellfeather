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
[] add brakeble props tat are relvant (think what would make in that zone sense look at the story.md) to that zone that have 3 tiers and each tair has a procentige chance to drop loot.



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
improvments to the hp/mp orbs:
	[] we want the number under the orb overlaying the numerical value (we already have good place for it there is kinda like a arrow under the orb so we can overlay it there)
	[] the orb graphics - ok i like how thay look but thay are too static ok we have the brighter splatches i would like you to make a noise funtion that is simualr to that and we animate the orb volexs such that the splotes travel truout the orb making it maybe look mor like bubling in a way.
	[] also round the voxel lerp to whole numbers (based on the number of voxels) we have now bopping of the voxels it some point whene i guess value is not whole

[] extend the dialog and cutsene background/border bit more down it now has in certain resolution 1-2 px hole
[] dialog typing needs imprvment we need to add some prasing that would for . and , we slow down bit the shoing speed. aslo can we do the animatio animation like a comming a bit from top to bottm, to make the typewriter animation more interesting.
[] ok dash should move forward were the player is faceing not the mouse

[] major re-work: ok wands, and bow needs it's own animation, and thay shuld provide it's own basic attack ok so for example fire want some light fire ball (weaker version of fire ball) and the idea is non of the basic attack cost mana, each basic attack should have bespoke icon and sound effects, we should aslo do this for melle weapons like mace should have diffrent attack then axe.
[] arrow his souds rodonkilas fix it.
[] arrow types should have effects or look deiffrently, you sohuld be able to visually see what arros you shoot and also the sound effects should be bespoke for each arrow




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



Combo System:
	make the combo system better: firt each carged up attack need to be bespoke like a combo finisher not just dmg buff (so difffent animation, effects, sound effects think of it as better version of the base abilty).
	send reward abilty switching when you do one finisher you can shortly after do abilty of the same category that will allso keep the charged up -> example A1 -> 1, 2, 3, [4] A2 -> [1], [] means the finisher so we ecorige the comboing in soft way. wen we reach the finisher the abilty should glow all in the category. the mutpile finisher comboig has 3 charges, we can also show that visualy by changing the build up icons to gold and then removing the charges from it. it nees to be always diffrent abilty so A1 -> 1, 2, 3, [4], 5, but we can do A1 -> 1, 2, 3, [4] A2 -> [1] A1 -> [1]

Rune crafting:
	basic rune crafting:
		tab 2 combine: for now lets for 6 tiers (each tier should change the "Back" stone of the rune make it more "fixed" so 1 tier one rune sotne is clearlly craked and the tier 6 is pristien with gold embostment or something like that so it is simply by lookin at the rune noticilbe the tier, it tool tip use simple T1 -> T6 in non verboese way) of base runes and we can just join them 3 -> 1 to upgrade them,
		tab 1 craft: to make rune from we use blank rune and thread. to craft the rune we should have mini game where you have like 9x9 board (of pixels) and you Draw the symbol, there should be a like a set of sybols that you know (already, hald in inventory) that you can click on and it lays over the 9x9 sami-trasparent layout of the rune (or you can free hand it). if you want to add pixel you use the hit the green line in the moving ampule (timing minigame), so you click wave button (make bespoke icon) to "draw" and you click and you play the minigame, the whole rune need like 80% qulity to be "correct" and if the rune was crafted to the 100% qulity it should get 5% power buff and tag [well made].

	so we need maybe expand the qust in act 2 to get the blank runes to also get the thread, and have tutorial in a way to make the rune crtafting (USE EXISTING SINGLE SHOT TUTORIALS), and part of the qust should be to sucussfuly craft the A rune of any kind.


mutliplyer introduced bugs also in offline mode:
[] cutscenes are borken the player does is wigelling and on online it kicks you from server.
[] nameplates moving from left-right are again broken not as bad as it was innitially but thay again are.
[] waypoint fire sometimes flickes when moving accross chunks





























  



