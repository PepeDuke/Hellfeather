window.HELLFEATHER_QUESTS = {
  "events": [
    {
      "speaker": "Matthew the Journeyman",
      "options": [
        {
          "text": "Take the commission",
          "reply": "TakeCommission"
        },
        {
          "text": "Farewell",
          "reply": "Leave"
        }
      ],
      "order": 1,
      "kind": "talk",
      "spot": 0,
      "realm": "Fenmarch",
      "chose": "Take the commission",
      "reply": "TakeCommission",
      "banner": "The Dead Woman's Reason",
      "quests": [
        {
          "quest": 0,
          "state": "Active",
          "journal": [
            "Matthew, a journeyman at",
            "the Crooked Raven, paid",
            "half to see a dying",
            "weaver, Jessa Brune.",
            "",
            "Ask for Sister Carmine at",
            "Saint Orra's Hospice, up",
            "the pilgrim road."
          ]
        }
      ],
      "gold": 100,
      "xp": 0,
      "gained": [],
      "rewards": []
    },
    {
      "speaker": "Reeve Hollan",
      "options": [
        {
          "text": "Take the bounty",
          "reply": "TakeBounty"
        },
        {
          "text": "Farewell",
          "reply": "Leave"
        }
      ],
      "order": 2,
      "kind": "talk",
      "spot": 2,
      "realm": "Fenmarch",
      "chose": "Take the bounty",
      "reply": "TakeBounty",
      "banner": "Feathers on the Ford",
      "quests": [
        {
          "quest": 1,
          "state": "Active",
          "journal": [
            "Reeve Hollan pays for",
            "ducks cleared off the",
            "Ford Road.",
            "Ducks cleared: 0/12",
            "",
            "Edda at the Rookery wants",
            "twelve black feathers.",
            "Carrying 0/12."
          ]
        }
      ],
      "gold": 0,
      "xp": 0,
      "gained": [],
      "rewards": []
    },
    {
      "speaker": "Sister Carmine",
      "options": [
        {
          "text": "Go to Jessa",
          "reply": "GoToJessa"
        },
        {
          "text": "Farewell",
          "reply": "Leave"
        }
      ],
      "order": 3,
      "kind": "talk",
      "spot": 13,
      "realm": "Hospice",
      "chose": "Go to Jessa",
      "reply": "GoToJessa",
      "banner": "Orra's Hospice",
      "quests": [
        {
          "quest": 0,
          "state": "Active",
          "journal": [
            "Sister Carmine let you in",
            "for ten minutes.",
            "",
            "Jessa lies in the outer",
            "ward, by the window."
          ]
        }
      ],
      "gold": 0,
      "xp": 0,
      "gained": [],
      "rewards": []
    },
    {
      "speaker": "Jessa Brune",
      "options": [
        {
          "text": "...",
          "reply": "JessaDies"
        }
      ],
      "order": 4,
      "kind": "talk",
      "spot": 14,
      "realm": "Hospice",
      "chose": "...",
      "reply": "JessaDies",
      "banner": "The Tithe-mark lives in you now",
      "quests": [
        {
          "quest": 0,
          "state": "Active",
          "journal": [
            "Jessa died holding your",
            "arm. Her mark lives in",
            "you now: silver threads",
            "running to the mountains.",
            "",
            "Return to Matthew at the",
            "Crooked Raven."
          ]
        },
        {
          "quest": 3,
          "state": "Active",
          "journal": [
            "Jessa Brune was a weaver.",
            "Marra Senn, who mends",
            "clothes in town, may have",
            "known her."
          ]
        }
      ],
      "gold": 0,
      "xp": 60,
      "gained": [],
      "rewards": []
    },
    {
      "speaker": "Matthew the Journeyman",
      "options": [
        {
          "text": "Take the gold and look at the runes",
          "reply": "MatthewPays"
        }
      ],
      "order": 5,
      "kind": "talk",
      "spot": 0,
      "realm": "Fenmarch",
      "chose": "Take the gold and look at the runes",
      "reply": "MatthewPays",
      "banner": "Jessa's garret is open above Pell's",
      "quests": [
        {
          "quest": 0,
          "state": "Done",
          "journal": [
            "Jessa gave you her reason",
            "and Matthew paid the",
            "rest. Her garret above",
            "Pell's stands open."
          ]
        },
        {
          "quest": 2,
          "state": "Active",
          "journal": [
            "Matthew says Jessa kept a",
            "garret above Pell's.",
            "",
            "Search it."
          ]
        }
      ],
      "gold": 100,
      "xp": 100,
      "gained": [],
      "rewards": [
        {
          "from": "Matthew",
          "pickOne": true,
          "items": [
            "RuneCleave",
            "RuneThrust",
            "RuneWarCry"
          ]
        }
      ]
    },
    {
      "speaker": "Marra Senn",
      "options": [
        {
          "text": "Take the thimble she holds out",
          "reply": "TakeThimble"
        },
        {
          "text": "Trade",
          "reply": "Browse"
        },
        {
          "text": "Farewell",
          "reply": "Leave"
        }
      ],
      "order": 6,
      "kind": "talk",
      "spot": 3,
      "realm": "Fenmarch",
      "chose": "Take the thimble she holds out",
      "reply": "TakeThimble",
      "quests": [
        {
          "quest": 3,
          "state": "Done",
          "journal": [
            "Marra gave you Jessa's",
            "thimble, and a warning:",
            "",
            "When you sever, the",
            "closing stroke faces the",
            "bearer. Never the heart."
          ]
        }
      ],
      "gold": 0,
      "xp": 80,
      "gained": [],
      "rewards": [
        {
          "from": "Marra",
          "pickOne": false,
          "items": [
            "MarrasThimble"
          ]
        }
      ]
    },
    {
      "speaker": "Jessa's desk",
      "options": [
        {
          "text": "Take them",
          "reply": "SearchGarret"
        },
        {
          "text": "Leave them",
          "reply": "Leave"
        }
      ],
      "order": 7,
      "kind": "talk",
      "spot": 16,
      "realm": "Garret",
      "chose": "Take them",
      "reply": "SearchGarret",
      "banner": "Someone is on the stair",
      "quests": [
        {
          "quest": 2,
          "state": "Active",
          "journal": [
            "In the garret: black",
            "honey, and a journal with",
            "a lantern and a moth",
            "inked on its last page.",
            "",
            "Someone waits on the",
            "stair outside."
          ]
        },
        {
          "quest": 4,
          "state": "Active",
          "journal": [
            "Jessa's journal ends on a",
            "lantern and a moth.",
            "",
            "Moth, a dealer in town,",
            "might know what it opens."
          ]
        }
      ],
      "gold": 0,
      "xp": 0,
      "gained": [
        {
          "item": "BlackHoney",
          "count": 1
        }
      ],
      "rewards": []
    },
    {
      "speaker": "Jessa's boots",
      "options": [
        {
          "text": "Take the boots",
          "reply": "TakeBoots"
        },
        {
          "text": "Leave them",
          "reply": "Leave"
        }
      ],
      "order": 8,
      "kind": "talk",
      "spot": 17,
      "realm": "Garret",
      "chose": "Take the boots",
      "reply": "TakeBoots",
      "quests": [],
      "gold": 0,
      "xp": 0,
      "gained": [
        {
          "item": "JessasWaterwalkers",
          "count": 1
        }
      ],
      "rewards": []
    },
    {
      "speaker": "Moth",
      "options": [
        {
          "text": "Turn to meet them",
          "reply": "MothRaid"
        }
      ],
      "order": 9,
      "kind": "talk",
      "spot": 4,
      "realm": "Fenmarch",
      "chose": "Turn to meet them",
      "reply": "MothRaid",
      "banner": "Moth's raid",
      "quests": [
        {
          "quest": 4,
          "state": "Active",
          "journal": [
            "Red Cuffs raided Moth's",
            "shop while you talked.",
            "",
            "Fight off the raiders."
          ]
        }
      ],
      "gold": 0,
      "xp": 0,
      "gained": [],
      "rewards": []
    },
    {
      "speaker": "Sister Vale",
      "options": [
        {
          "text": "...",
          "reply": "ValeWarns"
        }
      ],
      "order": 10,
      "kind": "talk",
      "spot": 5,
      "realm": "Fenmarch",
      "chose": "...",
      "reply": "ValeWarns",
      "banner": "The Red Cuffs come calling",
      "quests": [
        {
          "quest": 2,
          "state": "Active",
          "journal": [
            "Sister Vale warned you",
            "not to drink the honey.",
            "",
            "The Red Cuffs have come",
            "for you. Survive them."
          ]
        }
      ],
      "gold": 0,
      "xp": 0,
      "gained": [],
      "rewards": []
    },
    {
      "enemy": "BladelockArbalist",
      "rank": "Magic",
      "killXp": 26,
      "count": 1,
      "place": "Ravenford",
      "order": 11,
      "kind": "kill",
      "spot": -1,
      "realm": "Fenmarch",
      "banner": "The raiders are down. Moth is waiting",
      "quests": [
        {
          "quest": 4,
          "state": "Active",
          "journal": [
            "The raiders are down.",
            "",
            "Moth is waiting to talk."
          ]
        }
      ],
      "gold": 0,
      "xp": 0,
      "gained": [],
      "rewards": []
    },
    {
      "enemy": "Cuffman",
      "rank": "Rare",
      "killXp": 26,
      "count": 1,
      "place": "Ravenford",
      "order": 12,
      "kind": "kill",
      "spot": -1,
      "realm": "Fenmarch",
      "banner": "Rooms Remember: done",
      "quests": [
        {
          "quest": 2,
          "state": "Done",
          "journal": [
            "The Red Cuffs lie dead.",
            "The rooms remember what",
            "Jessa left in them."
          ]
        }
      ],
      "gold": 0,
      "xp": 120,
      "gained": [],
      "rewards": []
    },
    {
      "speaker": "Moth",
      "options": [
        {
          "text": "Take the grey ring",
          "reply": "TakeKey"
        }
      ],
      "order": 13,
      "kind": "talk",
      "spot": 4,
      "realm": "Fenmarch",
      "chose": "Take the grey ring",
      "reply": "TakeKey",
      "banner": "Moth holds out a grey ring",
      "quests": [
        {
          "quest": 4,
          "state": "Done",
          "journal": [
            "Moth gave you a grey",
            "ring. It opens what the",
            "Tithe keeps shut."
          ]
        },
        {
          "quest": 5,
          "state": "Active",
          "journal": [
            "Moth's grey ring opens",
            "doors the Tithe keeps",
            "shut.",
            "",
            "Old Hobb at the mill",
            "knows a low door at the",
            "water."
          ]
        }
      ],
      "gold": 0,
      "xp": 120,
      "gained": [],
      "rewards": [
        {
          "from": "Moth",
          "pickOne": false,
          "items": [
            "GreyKey"
          ]
        }
      ]
    },
    {
      "speaker": "Old Hobb",
      "options": [
        {
          "text": "Give him the grey ring",
          "reply": "OpenMillrace"
        },
        {
          "text": "Farewell",
          "reply": "Leave"
        }
      ],
      "order": 14,
      "kind": "talk",
      "spot": 15,
      "realm": "Mill",
      "chose": "Give him the grey ring",
      "reply": "OpenMillrace",
      "banner": "The Millrace Door",
      "quests": [
        {
          "quest": 5,
          "state": "Active",
          "journal": [
            "Old Hobb opened the",
            "millrace door.",
            "",
            "Go down beneath the mill."
          ]
        }
      ],
      "gold": 0,
      "xp": 0,
      "gained": [
        {
          "item": "GreyKey",
          "count": -1
        }
      ],
      "rewards": []
    },
    {
      "enemy": "EvilDuck",
      "rank": "Normal",
      "killXp": 10,
      "count": 4,
      "place": "The Ford Road",
      "order": 15,
      "kind": "kill",
      "spot": -1,
      "realm": "Fenmarch",
      "banner": "Orra's Crossing",
      "quests": [
        {
          "quest": 1,
          "state": "Active",
          "journal": [
            "Reeve Hollan pays for",
            "ducks cleared off the",
            "Ford Road.",
            "Ducks cleared: 4/12",
            "",
            "Edda at the Rookery wants",
            "twelve black feathers.",
            "Carrying 0/12."
          ]
        }
      ],
      "gold": 0,
      "xp": 0,
      "gained": [],
      "rewards": []
    },
    {
      "enemy": "RoadDrake",
      "rank": "Rare",
      "killXp": 25,
      "count": 1,
      "place": "The Ford Road",
      "order": 16,
      "kind": "kill",
      "spot": -1,
      "realm": "Fenmarch",
      "quests": [
        {
          "quest": 1,
          "state": "Active",
          "journal": [
            "Reeve Hollan pays for",
            "ducks cleared off the",
            "Ford Road.",
            "Ducks cleared: 5/12",
            "",
            "Edda at the Rookery wants",
            "twelve black feathers.",
            "Carrying 0/12."
          ]
        }
      ],
      "gold": 0,
      "xp": 0,
      "gained": [],
      "rewards": []
    },
    {
      "enemy": "EvilDuck",
      "rank": "Normal",
      "killXp": 10,
      "count": 1,
      "place": "The Ford Road",
      "order": 17,
      "kind": "kill",
      "spot": -1,
      "realm": "Fenmarch",
      "quests": [
        {
          "quest": 1,
          "state": "Active",
          "journal": [
            "Reeve Hollan pays for",
            "ducks cleared off the",
            "Ford Road.",
            "Ducks cleared: 6/12",
            "",
            "Edda at the Rookery wants",
            "twelve black feathers.",
            "Carrying 0/12."
          ]
        }
      ],
      "gold": 0,
      "xp": 0,
      "gained": [],
      "rewards": []
    },
    {
      "enemy": "CarrionRook",
      "rank": "Normal",
      "killXp": 6,
      "count": 4,
      "place": "The Ford Road",
      "order": 18,
      "kind": "kill",
      "spot": -1,
      "realm": "Fenmarch",
      "quests": [
        {
          "quest": 1,
          "state": "Active",
          "journal": [
            "Reeve Hollan pays for",
            "ducks cleared off the",
            "Ford Road.",
            "Ducks cleared: 10/12",
            "",
            "Edda at the Rookery wants",
            "twelve black feathers.",
            "Carrying 0/12."
          ]
        }
      ],
      "gold": 0,
      "xp": 0,
      "gained": [],
      "rewards": []
    },
    {
      "enemy": "EvilDuck",
      "rank": "Normal",
      "killXp": 10,
      "count": 2,
      "place": "The Ford Road",
      "order": 19,
      "kind": "kill",
      "spot": -1,
      "realm": "Fenmarch",
      "quests": [
        {
          "quest": 1,
          "state": "Active",
          "journal": [
            "Reeve Hollan pays for",
            "ducks cleared off the",
            "Ford Road.",
            "The road is clear. Tell",
            "the Reeve.",
            "",
            "Edda at the Rookery wants",
            "twelve black feathers.",
            "Carrying 0/12."
          ]
        }
      ],
      "gold": 0,
      "xp": 0,
      "gained": [],
      "rewards": []
    },
    {
      "speaker": "Reeve Hollan",
      "options": [
        {
          "text": "Take the bounty",
          "reply": "ClaimBounty"
        }
      ],
      "order": 20,
      "kind": "talk",
      "spot": 2,
      "realm": "Fenmarch",
      "chose": "Take the bounty",
      "reply": "ClaimBounty",
      "banner": "Old Greyneck is dead",
      "quests": [
        {
          "quest": 1,
          "state": "Active",
          "journal": [
            "Reeve Hollan pays for",
            "ducks cleared off the",
            "Ford Road.",
            "The Reeve has paid.",
            "",
            "Edda at the Rookery wants",
            "twelve black feathers.",
            "Carrying 0/12."
          ]
        }
      ],
      "gold": 80,
      "xp": 60,
      "gained": [],
      "rewards": []
    },
    {
      "order": 21,
      "kind": "arrive",
      "spot": -1,
      "realm": "Undercroft",
      "banner": "The Millrace Undercroft",
      "quests": [
        {
          "quest": 5,
          "state": "Active",
          "journal": [
            "The Undercroft runs deep",
            "under Hobb's Mill.",
            "",
            "Find Mardra below."
          ]
        }
      ],
      "gold": 0,
      "xp": 0,
      "gained": [],
      "rewards": []
    },
    {
      "enemy": "Mardra",
      "rank": "Unique",
      "killXp": 600,
      "count": 1,
      "place": "The Undercroft, deeper",
      "order": 22,
      "kind": "kill",
      "spot": -1,
      "realm": "UndercroftDeep",
      "banner": "Mardra falls. Her ring cracks",
      "quests": [
        {
          "quest": 5,
          "state": "Active",
          "journal": [
            "Mardra is dead and her",
            "ring cracked through.",
            "",
            "Sever the ring on its",
            "pedestal."
          ]
        }
      ],
      "gold": 0,
      "xp": 0,
      "gained": [],
      "rewards": []
    },
    {
      "speaker": "The ring pedestal",
      "options": [
        {
          "text": "Sever",
          "reply": "Sever"
        }
      ],
      "order": 23,
      "kind": "talk",
      "spot": 20,
      "realm": "UndercroftDeep",
      "chose": "Sever",
      "reply": "Sever",
      "banner": "The first Severing",
      "quests": [
        {
          "quest": 5,
          "state": "Active",
          "journal": [
            "The first Severing is",
            "done.",
            "",
            "Someone watches from the",
            "mill stair. Go up and",
            "speak with her."
          ]
        }
      ],
      "gold": 0,
      "xp": 300,
      "gained": [
        {
          "item": "RuneSummonCrows",
          "count": 1
        },
        {
          "item": "MardrasRingShards",
          "count": 1
        }
      ],
      "rewards": []
    },
    {
      "speaker": "Edda the Ravenkeeper",
      "options": [
        {
          "text": "Hand over twelve feathers",
          "reply": "GiveFeathers"
        },
        {
          "text": "Trade",
          "reply": "Browse"
        },
        {
          "text": "What have the ravens found?",
          "reply": "Hoard"
        },
        {
          "text": "Farewell",
          "reply": "Leave"
        }
      ],
      "order": 24,
      "kind": "talk",
      "spot": 1,
      "realm": "Fenmarch",
      "chose": "Hand over twelve feathers",
      "reply": "GiveFeathers",
      "quests": [
        {
          "quest": 1,
          "state": "Done",
          "journal": [
            "The Ford Road is clear",
            "and the ravens are fed."
          ]
        }
      ],
      "gold": 0,
      "xp": 60,
      "gained": [
        {
          "item": "BlackFeather",
          "count": -12
        }
      ],
      "rewards": [
        {
          "from": "Edda",
          "pickOne": false,
          "items": [
            "EddasQuillCharm"
          ]
        }
      ]
    },
    {
      "speaker": "Lise Hobb",
      "options": [
        {
          "text": "...",
          "reply": "LiseWindow"
        }
      ],
      "order": 25,
      "kind": "talk",
      "spot": 6,
      "realm": "Fenmarch",
      "chose": "...",
      "reply": "LiseWindow",
      "quests": [
        {
          "quest": 5,
          "state": "Done",
          "journal": [
            "Lise Hobb knew you from",
            "an inn window, two years",
            "ago.",
            "Act I is over. The road",
            "north past the hospice",
            "leads to the Thornmere."
          ]
        },
        {
          "quest": 7,
          "state": "Active",
          "journal": [
            "Jessa learned to weave at",
            "the Cloister of Looms in",
            "Thornwick, the town past",
            "the encampment.",
            "",
            "Ask for Mistress Agnet at",
            "the Cloister's door."
          ]
        }
      ],
      "gold": 0,
      "xp": 0,
      "gained": [],
      "rewards": []
    },
    {
      "speaker": "Interlude I",
      "options": [
        {
          "text": "Follow the road north (Act II)",
          "reply": "Interlude"
        }
      ],
      "order": 26,
      "kind": "talk",
      "spot": 6,
      "realm": "Thornmere",
      "chose": "Follow the road north (Act II)",
      "reply": "Interlude",
      "banner": "Act II: Rooms Remember",
      "quests": [],
      "gold": 0,
      "xp": 0,
      "gained": [],
      "rewards": []
    },
    {
      "speaker": "Pilgrim Mother Hesk",
      "options": [
        {
          "text": "I'll clear the road",
          "reply": "HeskRoad"
        },
        {
          "text": "Trade",
          "reply": "Browse"
        },
        {
          "text": "Farewell",
          "reply": "Leave"
        }
      ],
      "order": 27,
      "kind": "talk",
      "spot": 22,
      "realm": "Thornmere",
      "chose": "I'll clear the road",
      "reply": "HeskRoad",
      "banner": "The Hospice Road",
      "quests": [
        {
          "quest": 6,
          "state": "Active",
          "journal": [
            "Pilgrim Mother Hesk asks",
            "you to clear the Hospice",
            "Road: cut down the hanged",
            "and kill the swan that",
            "leads the Thornmere's.",
            "",
            "Hanged cut down: 0/6"
          ]
        }
      ],
      "gold": 0,
      "xp": 0,
      "gained": [],
      "rewards": []
    },
    {
      "speaker": "Mistress Agnet",
      "options": [
        {
          "text": "Go below",
          "reply": "AgnetFile"
        },
        {
          "text": "Farewell",
          "reply": "Leave"
        }
      ],
      "order": 28,
      "kind": "talk",
      "spot": 29,
      "realm": "Thornmere",
      "chose": "Go below",
      "reply": "AgnetFile",
      "banner": "Laws of Weaving",
      "quests": [
        {
          "quest": 7,
          "state": "Active",
          "journal": [
            "Mistress Agnet keeps",
            "Jessa's file in the",
            "expulsion archive under",
            "the Cloister of Looms.",
            "",
            "Find it."
          ]
        }
      ],
      "gold": 0,
      "xp": 0,
      "gained": [],
      "rewards": []
    },
    {
      "speaker": "A Red Cuff at the gate",
      "options": [
        {
          "text": "Pay fifty",
          "reply": "PayTithe"
        },
        {
          "text": "I'm with Mother Hesk's pilgrims",
          "reply": "BluffCuffs"
        },
        {
          "text": "Draw on them",
          "reply": "FightCuffs"
        },
        {
          "text": "Farewell",
          "reply": "Leave"
        }
      ],
      "order": 29,
      "kind": "talk",
      "spot": 36,
      "realm": "Thornmere",
      "chose": "Pay fifty",
      "reply": "PayTithe",
      "quests": [
        {
          "quest": 8,
          "state": "Active",
          "journal": [
            "The Tithe-House keeps its",
            "ledgers in a chest by",
            "its door. Steal them."
          ]
        }
      ],
      "gold": -50,
      "xp": 0,
      "gained": [],
      "rewards": []
    },
    {
      "speaker": "The Tithe-House",
      "options": [
        {
          "text": "Take the ledgers",
          "reply": "StealLedgers"
        },
        {
          "text": "Leave",
          "reply": "Leave"
        }
      ],
      "order": 30,
      "kind": "talk",
      "spot": 30,
      "realm": "Thornmere",
      "chose": "Take the ledgers",
      "reply": "StealLedgers",
      "banner": "The Barred Eye Ledgers",
      "quests": [
        {
          "quest": 8,
          "state": "Active",
          "journal": [
            "The ledgers are yours.",
            "Its guards are not done",
            "with you."
          ]
        }
      ],
      "gold": 0,
      "xp": 0,
      "gained": [
        {
          "item": "TitheLedger",
          "count": 1
        }
      ],
      "rewards": []
    },
    {
      "enemy": "TitheHanged",
      "rank": "Magic",
      "killXp": 24,
      "count": 6,
      "place": "The Thornmere",
      "order": 31,
      "kind": "kill",
      "spot": -1,
      "realm": "Thornmere",
      "quests": [
        {
          "quest": 6,
          "state": "Active",
          "journal": [
            "The hanged are down. All",
            "of them wore the tithe.",
            "",
            "The swan matriarch still",
            "nests in the Shallows."
          ]
        }
      ],
      "gold": 0,
      "xp": 0,
      "gained": [],
      "rewards": []
    },
    {
      "enemy": "SwanMatriarch",
      "rank": "Unique",
      "killXp": 700,
      "count": 1,
      "place": "Thornmere Shallows",
      "order": 32,
      "kind": "kill",
      "spot": -1,
      "realm": "Thornmere",
      "banner": "The Swan Matriarch is dead",
      "quests": [
        {
          "quest": 6,
          "state": "Active",
          "journal": [
            "The road is clear and the",
            "matriarch is dead.",
            "",
            "Tell Mother Hesk."
          ]
        }
      ],
      "gold": 0,
      "xp": 0,
      "gained": [],
      "rewards": []
    },
    {
      "enemy": "Cuffman",
      "rank": "Rare",
      "killXp": 26,
      "count": 1,
      "place": "Thornwick",
      "order": 33,
      "kind": "kill",
      "spot": -1,
      "realm": "Thornmere",
      "banner": "The Barred Eye Ledgers: done",
      "quests": [
        {
          "quest": 8,
          "state": "Done",
          "journal": [
            "Codes like C-R17 are",
            "people. Of Jessa's 26",
            "names, 7 were her dead.",
            "19 were added."
          ]
        },
        {
          "quest": 9,
          "state": "Active",
          "journal": [
            "The ledgers name a firm:",
            "Journeyman & Vale,",
            "Factors, above the",
            "Clothiers' Guildhall."
          ]
        }
      ],
      "gold": 150,
      "xp": 250,
      "gained": [],
      "rewards": []
    },
    {
      "speaker": "Pilgrim Mother Hesk",
      "options": [
        {
          "text": "Take the buckler",
          "reply": "HeskPays"
        }
      ],
      "order": 34,
      "kind": "talk",
      "spot": 22,
      "realm": "Thornmere",
      "chose": "Take the buckler",
      "reply": "HeskPays",
      "banner": "The Hospice Road: done",
      "quests": [
        {
          "quest": 6,
          "state": "Done",
          "journal": [
            "The Hospice Road is clear.",
            "Hesk's pilgrims walk it,",
            "still sure of the hospice."
          ]
        }
      ],
      "gold": 0,
      "xp": 250,
      "gained": [],
      "rewards": [
        {
          "from": "Hesk",
          "pickOne": false,
          "items": [
            "SwanboneBuckler"
          ]
        }
      ]
    },
    {
      "speaker": "Journeyman & Vale, Factors",
      "options": [
        {
          "text": "Open the ledger",
          "reply": "OpenArchive"
        },
        {
          "text": "Leave",
          "reply": "Leave"
        }
      ],
      "order": 35,
      "kind": "talk",
      "spot": 32,
      "realm": "Thornmere",
      "chose": "Open the ledger",
      "reply": "OpenArchive",
      "banner": "The Burning Archive",
      "quests": [
        {
          "quest": 9,
          "state": "Active",
          "journal": [
            "Red Cuffs fired the rooms.",
            "Get what you can out, and",
            "put them down."
          ]
        }
      ],
      "gold": 0,
      "xp": 0,
      "gained": [],
      "rewards": []
    },
    {
      "enemy": "Cuffman",
      "rank": "Rare",
      "killXp": 26,
      "count": 1,
      "place": "Thornwick",
      "order": 36,
      "kind": "kill",
      "spot": -1,
      "realm": "Thornmere",
      "banner": "You got the files out",
      "quests": [
        {
          "quest": 9,
          "state": "Active",
          "journal": [
            "Matthew waits by the",
            "Guildhall."
          ]
        }
      ],
      "gold": 0,
      "xp": 250,
      "gained": [],
      "rewards": []
    },
    {
      "speaker": "Matthew the Journeyman",
      "options": [
        {
          "text": "Take it back",
          "reply": "MatthewQuarrel"
        }
      ],
      "order": 37,
      "kind": "talk",
      "spot": 33,
      "realm": "Thornmere",
      "chose": "Take it back",
      "reply": "MatthewQuarrel",
      "banner": "The Journeyman's Archive: done",
      "quests": [
        {
          "quest": 9,
          "state": "Done",
          "journal": [
            "Your quarrel stopped",
            "against his coat. He gave",
            "it back. Improved?"
          ]
        },
        {
          "quest": 10,
          "state": "Active",
          "journal": [
            "Sister Vale is at the",
            "encampment, at night."
          ]
        }
      ],
      "gold": 0,
      "xp": 300,
      "gained": [
        {
          "item": "BentQuarrel",
          "count": 1
        },
        {
          "item": "LisesFile",
          "count": 1
        }
      ],
      "rewards": []
    },
    {
      "speaker": "The expulsion archive",
      "options": [
        {
          "text": "Take the file",
          "reply": "ReadFile"
        },
        {
          "text": "Leave",
          "reply": "Leave"
        }
      ],
      "order": 38,
      "kind": "talk",
      "spot": 40,
      "realm": "Cloister",
      "chose": "Take the file",
      "reply": "ReadFile",
      "banner": "Jessa's file",
      "quests": [
        {
          "quest": 7,
          "state": "Active",
          "journal": [
            "Instability of retention.",
            "Jessa was expelled for",
            "holding what she wove.",
            "",
            "Agnet will teach you."
          ]
        }
      ],
      "gold": 0,
      "xp": 150,
      "gained": [],
      "rewards": []
    },
    {
      "speaker": "Sister Vale",
      "options": [
        {
          "text": "Go to the cellar",
          "reply": "ValeRecords"
        },
        {
          "text": "Farewell",
          "reply": "Leave"
        }
      ],
      "order": 39,
      "kind": "talk",
      "spot": 26,
      "realm": "Thornmere",
      "chose": "Go to the cellar",
      "reply": "ValeRecords",
      "banner": "Records of the Dead",
      "quests": [
        {
          "quest": 10,
          "state": "Active",
          "journal": [
            "The Records Cellar under",
            "Saint Orra's, on Orra's",
            "Hill. Vale buys you time",
            "with the boiler.",
            "",
            "Find the cabinet marked",
            "DECEASED - TRANSFERRED."
          ]
        }
      ],
      "gold": 0,
      "xp": 0,
      "gained": [],
      "rewards": []
    },
    {
      "speaker": "Mistress Agnet",
      "options": [
        {
          "text": "Learn at the Loom",
          "reply": "AgnetTutorial"
        },
        {
          "text": "Farewell",
          "reply": "Leave"
        }
      ],
      "order": 40,
      "kind": "talk",
      "spot": 29,
      "realm": "Thornmere",
      "chose": "Learn at the Loom",
      "reply": "AgnetTutorial",
      "quests": [
        {
          "quest": 7,
          "state": "Active",
          "journal": [
            "Inscribe at the Loom in",
            "Thornwick: water-repel,",
            "then hold. Both go wrong",
            "first."
          ]
        }
      ],
      "gold": 0,
      "xp": 0,
      "gained": [],
      "rewards": []
    },
    {
      "speaker": "The Inscription Loom",
      "options": [
        {
          "text": "Take the thread",
          "reply": "Inscribe"
        },
        {
          "text": "Leave",
          "reply": "Leave"
        }
      ],
      "order": 41,
      "kind": "talk",
      "spot": 34,
      "realm": "Thornmere",
      "chose": "Take the thread",
      "reply": "Inscribe",
      "banner": "Return to the Loom to weave a rune",
      "quests": [
        {
          "quest": 7,
          "state": "Active",
          "journal": [
            "Take a blank and thread.",
            "Use the Inscription Loom.",
            "Weave any rune at 80%",
            "or better. Hesk sells",
            "spare supplies."
          ]
        }
      ],
      "gold": 0,
      "xp": 200,
      "gained": [
        {
          "item": "LawsOfWeaving",
          "count": 1
        },
        {
          "item": "RuneThread",
          "count": 3
        }
      ],
      "rewards": [
        {
          "from": "Agnet",
          "pickOne": false,
          "items": [
            "BlankRune",
            "BlankRune",
            "BlankRune"
          ]
        }
      ]
    },
    {
      "order": 42,
      "kind": "craft",
      "spot": 34,
      "realm": "Thornmere",
      "chose": "Weave a rune",
      "reply": "Carve",
      "banner": "Laws of Weaving complete",
      "quests": [
        {
          "quest": 7,
          "state": "Done",
          "journal": [
            "The thread held.",
            "You wove your first rune."
          ]
        }
      ],
      "gold": 0,
      "xp": 0,
      "gained": [
        {
          "item": "RuneCleave",
          "count": 1
        },
        {
          "item": "BlankRune",
          "count": -1
        },
        {
          "item": "RuneThread",
          "count": -1
        }
      ],
      "rewards": []
    },
    {
      "speaker": "DECEASED - TRANSFERRED",
      "options": [
        {
          "text": "Take the papers",
          "reply": "ReadTransferred"
        },
        {
          "text": "Leave",
          "reply": "Leave"
        }
      ],
      "order": 43,
      "kind": "talk",
      "spot": 41,
      "realm": "RecordsCellar",
      "chose": "Take the papers",
      "reply": "ReadTransferred",
      "banner": "COMPATIBLE SUCCESSOR",
      "quests": [
        {
          "quest": 10,
          "state": "Active",
          "journal": [
            "Jessa's admission, signed",
            "by Matthew. COMPATIBLE",
            "SUCCESSOR: Wren Carrow.",
            "Corvin Hale is alive.",
            "",
            "Back to Vale."
          ]
        }
      ],
      "gold": 0,
      "xp": 250,
      "gained": [],
      "rewards": []
    },
    {
      "speaker": "Pilgrim Mother Hesk",
      "options": [
        {
          "text": "Tell her what the hospice does",
          "reply": "TellPilgrims"
        },
        {
          "text": "Trade",
          "reply": "Browse"
        },
        {
          "text": "Farewell",
          "reply": "Leave"
        }
      ],
      "order": 44,
      "kind": "talk",
      "spot": 22,
      "realm": "Thornmere",
      "chose": "Tell her what the hospice does",
      "reply": "TellPilgrims",
      "banner": "Half the pilgrims strike their tents",
      "quests": [],
      "gold": 0,
      "xp": 100,
      "gained": [],
      "rewards": []
    },
    {
      "speaker": "Sister Vale",
      "options": [
        {
          "text": "Take the hospice key",
          "reply": "ValeKey"
        }
      ],
      "order": 45,
      "kind": "talk",
      "spot": 26,
      "realm": "Thornmere",
      "chose": "Take the hospice key",
      "reply": "ValeKey",
      "banner": "The south wing is open",
      "quests": [
        {
          "quest": 10,
          "state": "Done",
          "journal": [
            "Vale gave you the hospice",
            "key. The south wing is",
            "open to you."
          ]
        },
        {
          "quest": 11,
          "state": "Active",
          "journal": [
            "The south wing of Saint",
            "Orra's, on Orra's Hill."
          ]
        }
      ],
      "gold": 0,
      "xp": 150,
      "gained": [
        {
          "item": "HospiceKey",
          "count": 1
        }
      ],
      "rewards": []
    },
    {
      "order": 46,
      "kind": "arrive",
      "spot": -1,
      "realm": "SouthWing",
      "banner": "Saint Orra's: South Wing",
      "quests": [
        {
          "quest": 11,
          "state": "Active",
          "journal": [
            "Corvin Hale is kept in a",
            "cell on the wing's lower",
            "floor. Free him."
          ]
        }
      ],
      "gold": 0,
      "xp": 0,
      "gained": [],
      "rewards": []
    },
    {
      "speaker": "Corvin Hale",
      "options": [
        {
          "text": "Break the chain",
          "reply": "FreeCorvin"
        }
      ],
      "order": 47,
      "kind": "talk",
      "spot": 42,
      "realm": "SouthWingDeep",
      "chose": "Break the chain",
      "reply": "FreeCorvin",
      "banner": "Corvin Hale is free",
      "quests": [
        {
          "quest": 11,
          "state": "Active",
          "journal": [
            "Corvin is free. Sister",
            "Carmine waits in the",
            "relay chapel below."
          ]
        }
      ],
      "gold": 0,
      "xp": 200,
      "gained": [],
      "rewards": []
    },
    {
      "order": 48,
      "kind": "arrive",
      "spot": -1,
      "realm": "RelayChapel",
      "banner": "The Relay Chapel",
      "quests": [
        {
          "quest": 11,
          "state": "Active",
          "journal": [
            "Corvin is free. Sister",
            "Carmine waits in the",
            "relay chapel below.",
            "",
            "Ten minutes. Then the",
            "building fights too."
          ]
        }
      ],
      "gold": 0,
      "xp": 0,
      "gained": [],
      "rewards": []
    },
    {
      "enemy": "RedWarden",
      "rank": "Unique",
      "killXp": 1200,
      "count": 1,
      "place": "The Relay Chapel",
      "order": 49,
      "kind": "kill",
      "spot": -1,
      "realm": "RelayChapel",
      "banner": "Sister Carmine sits down, and stops",
      "quests": [
        {
          "quest": 11,
          "state": "Active",
          "journal": [
            "Carmine is dead. Sever",
            "the relay at its socket",
            "with the grey key."
          ]
        }
      ],
      "gold": 0,
      "xp": 0,
      "gained": [],
      "rewards": []
    },
    {
      "speaker": "The relay socket",
      "options": [
        {
          "text": "Sever the relay",
          "reply": "SeverRelay"
        },
        {
          "text": "Leave",
          "reply": "Leave"
        }
      ],
      "order": 50,
      "kind": "talk",
      "spot": 43,
      "realm": "RelayChapel",
      "chose": "Sever the relay",
      "reply": "SeverRelay",
      "banner": "The hospice relay is cut",
      "quests": [
        {
          "quest": 11,
          "state": "Active",
          "journal": [
            "The relay is cut. Vale",
            "waits at the encampment."
          ]
        }
      ],
      "gold": 0,
      "xp": 600,
      "gained": [
        {
          "item": "CarminesQuill",
          "count": 1
        }
      ],
      "rewards": []
    },
    {
      "speaker": "Sister Vale",
      "options": [
        {
          "text": "...",
          "reply": "ValeBox"
        }
      ],
      "order": 51,
      "kind": "talk",
      "spot": 26,
      "realm": "Thornmere",
      "chose": "...",
      "reply": "ValeBox",
      "quests": [
        {
          "quest": 11,
          "state": "Done",
          "journal": [
            "I opened the box.",
            "",
            "Act II is over."
          ]
        }
      ],
      "gold": 0,
      "xp": 0,
      "gained": [],
      "rewards": []
    },
    {
      "speaker": "Interlude II",
      "options": [
        {
          "text": "End of Act II",
          "reply": "Interlude"
        }
      ],
      "order": 52,
      "kind": "talk",
      "spot": 26,
      "realm": "Thornmere",
      "chose": "End of Act II",
      "reply": "Interlude",
      "banner": "The end of Act II. Act III is still to come",
      "quests": [],
      "gold": 0,
      "xp": 0,
      "gained": [],
      "rewards": []
    }
  ],
  "quests": [
    {
      "index": 0,
      "title": "The Dead Woman's Reason",
      "act": 1,
      "state": "Done",
      "journal": [
        "Jessa gave you her reason",
        "and Matthew paid the",
        "rest. Her garret above",
        "Pell's stands open."
      ]
    },
    {
      "index": 1,
      "title": "Feathers on the Ford",
      "act": 1,
      "state": "Done",
      "journal": [
        "The Ford Road is clear",
        "and the ravens are fed."
      ]
    },
    {
      "index": 2,
      "title": "Rooms Remember",
      "act": 1,
      "state": "Done",
      "journal": [
        "The Red Cuffs lie dead.",
        "The rooms remember what",
        "Jessa left in them."
      ]
    },
    {
      "index": 3,
      "title": "The Seamstress's Grudge",
      "act": 1,
      "state": "Done",
      "journal": [
        "Marra gave you Jessa's",
        "thimble, and a warning:",
        "",
        "When you sever, the",
        "closing stroke faces the",
        "bearer. Never the heart."
      ]
    },
    {
      "index": 4,
      "title": "Things Sold in the Dark",
      "act": 1,
      "state": "Done",
      "journal": [
        "Moth gave you a grey",
        "ring. It opens what the",
        "Tithe keeps shut."
      ]
    },
    {
      "index": 5,
      "title": "The Millrace Door",
      "act": 1,
      "state": "Done",
      "journal": [
        "Lise Hobb knew you from",
        "an inn window, two years",
        "ago.",
        "Act I is over. The road",
        "north past the hospice",
        "leads to the Thornmere."
      ]
    },
    {
      "index": 6,
      "title": "The Hospice Road",
      "act": 2,
      "state": "Done",
      "journal": [
        "The Hospice Road is clear.",
        "Hesk's pilgrims walk it,",
        "still sure of the hospice."
      ]
    },
    {
      "index": 7,
      "title": "Laws of Weaving",
      "act": 2,
      "state": "Done",
      "journal": [
        "The thread held.",
        "You wove your first rune."
      ]
    },
    {
      "index": 8,
      "title": "The Barred Eye Ledgers",
      "act": 2,
      "state": "Done",
      "journal": [
        "Codes like C-R17 are",
        "people. Of Jessa's 26",
        "names, 7 were her dead.",
        "19 were added."
      ]
    },
    {
      "index": 9,
      "title": "The Journeyman's Archive",
      "act": 2,
      "state": "Done",
      "journal": [
        "Your quarrel stopped",
        "against his coat. He gave",
        "it back. Improved?"
      ]
    },
    {
      "index": 10,
      "title": "Records of the Dead",
      "act": 2,
      "state": "Done",
      "journal": [
        "Vale gave you the hospice",
        "key. The south wing is",
        "open to you."
      ]
    },
    {
      "index": 11,
      "title": "The South Wing",
      "act": 2,
      "state": "Done",
      "journal": [
        "I opened the box.",
        "",
        "Act II is over."
      ]
    }
  ],
  "spots": [
    {
      "id": 0,
      "kind": "Person",
      "person": "Matthew",
      "title": "Matthew",
      "realm": "Fenmarch",
      "place": "Ravenford"
    },
    {
      "id": 1,
      "kind": "Person",
      "person": "Edda",
      "title": "Edda the Ravenkeeper",
      "realm": "Fenmarch",
      "place": "Ravenford",
      "shop": "THE ROOKERY"
    },
    {
      "id": 2,
      "kind": "Person",
      "person": "Reeve",
      "title": "Reeve Hollan",
      "realm": "Fenmarch",
      "place": "Ravenford"
    },
    {
      "id": 3,
      "kind": "Person",
      "person": "Marra",
      "title": "Marra Senn",
      "realm": "Fenmarch",
      "place": "Ravenford",
      "shop": "SENN'S NEEDLEHOUSE"
    },
    {
      "id": 4,
      "kind": "Person",
      "person": "Moth",
      "title": "Moth",
      "realm": "Fenmarch",
      "place": "Ravenford",
      "shop": "THE LANTERN & MOTH"
    },
    {
      "id": 5,
      "kind": "Person",
      "person": "Vale",
      "title": "Sister Vale",
      "realm": "Fenmarch",
      "place": "Ravenford"
    },
    {
      "id": 6,
      "kind": "Person",
      "person": "Lise",
      "title": "Lise Hobb",
      "realm": "Fenmarch",
      "place": "Hobb's Mill"
    },
    {
      "id": 7,
      "kind": "Person",
      "person": "CrossingTrader",
      "title": "Edda, Crossing Factor",
      "realm": "OrrasCrossing",
      "place": "Orra's Crossing",
      "shop": "THE ROOKERY"
    },
    {
      "id": 8,
      "kind": "PartyBoard",
      "person": "None",
      "title": "Party Board",
      "realm": "OrrasCrossing",
      "place": "Orra's Crossing"
    },
    {
      "id": 9,
      "kind": "Leaderboard",
      "person": "None",
      "title": "Leaderboard",
      "realm": "OrrasCrossing",
      "place": "Orra's Crossing"
    },
    {
      "id": 10,
      "kind": "Person",
      "person": "CrossingMoth",
      "title": "Moth's Cousin",
      "realm": "OrrasCrossing",
      "place": "Orra's Crossing",
      "shop": "THE LANTERN & MOTH"
    },
    {
      "id": 11,
      "kind": "Person",
      "person": "CrossingInnkeeper",
      "title": "Bram, Dry Feather Host",
      "realm": "OrrasCrossing",
      "place": "Orra's Crossing",
      "shop": "SENN'S NEEDLEHOUSE"
    },
    {
      "id": 12,
      "kind": "Person",
      "person": "None",
      "title": "",
      "realm": "OrrasCrossing",
      "place": "Orra's Crossing"
    },
    {
      "id": 13,
      "kind": "Person",
      "person": "Carmine",
      "title": "Sister Carmine",
      "realm": "Hospice",
      "place": "Orra's Hospice"
    },
    {
      "id": 14,
      "kind": "Person",
      "person": "Jessa",
      "title": "Jessa Brune",
      "realm": "Hospice",
      "place": "Orra's Hospice"
    },
    {
      "id": 15,
      "kind": "Person",
      "person": "OldHobb",
      "title": "Old Hobb",
      "realm": "Mill",
      "place": "Hobb's Mill"
    },
    {
      "id": 16,
      "kind": "Garret",
      "person": "None",
      "title": "Jessa's desk",
      "realm": "Garret",
      "place": "Jessa's garret"
    },
    {
      "id": 17,
      "kind": "Boots",
      "person": "None",
      "title": "Jessa's boots",
      "realm": "Garret",
      "place": "Jessa's garret"
    },
    {
      "id": 18,
      "kind": "Bearer",
      "person": "None",
      "title": "Hollowed Bearer",
      "realm": "Undercroft",
      "place": "The Millrace Undercroft"
    },
    {
      "id": 19,
      "kind": "Bearer",
      "person": "None",
      "title": "Hollowed Bearer",
      "realm": "UndercroftDeep",
      "place": "The Undercroft, deeper"
    },
    {
      "id": 20,
      "kind": "Pedestal",
      "person": "None",
      "title": "Ring pedestal",
      "realm": "UndercroftDeep",
      "place": "The Undercroft, deeper"
    },
    {
      "id": 21,
      "kind": "Remains",
      "person": "None",
      "title": "A child, wrapped",
      "realm": "UndercroftDeep",
      "place": "The Undercroft, deeper"
    },
    {
      "id": 22,
      "kind": "Person",
      "person": "Hesk",
      "title": "Pilgrim Mother Hesk",
      "realm": "Thornmere",
      "place": "The Pilgrims' Encampment",
      "shop": "HESK'S WAGON"
    },
    {
      "id": 23,
      "kind": "Person",
      "person": "Tolly",
      "title": "Tolly the Tinker",
      "realm": "Thornmere",
      "place": "The Pilgrims' Encampment",
      "shop": "TOLLY'S CART"
    },
    {
      "id": 24,
      "kind": "Person",
      "person": "Corvin",
      "title": "Corvin Hale, the Ringwright",
      "realm": "Thornmere",
      "place": "The Pilgrims' Encampment"
    },
    {
      "id": 25,
      "kind": "Person",
      "person": "EddaRaven",
      "title": "Edda's raven",
      "realm": "Thornmere",
      "place": "The Pilgrims' Encampment"
    },
    {
      "id": 26,
      "kind": "Person",
      "person": "Vale",
      "title": "Sister Vale",
      "realm": "Thornmere",
      "place": "The Pilgrims' Encampment"
    },
    {
      "id": 27,
      "kind": "Person",
      "person": "Pilgrim",
      "title": "A pilgrim",
      "realm": "Thornmere",
      "place": "The Pilgrims' Encampment"
    },
    {
      "id": 28,
      "kind": "Person",
      "person": "Pilgrim",
      "title": "A pilgrim at the table",
      "realm": "Thornmere",
      "place": "The Pilgrims' Encampment"
    },
    {
      "id": 29,
      "kind": "Person",
      "person": "Agnet",
      "title": "Mistress Agnet",
      "realm": "Thornmere",
      "place": "Thornwick"
    },
    {
      "id": 30,
      "kind": "Ledgers",
      "person": "None",
      "title": "The Tithe-House",
      "realm": "Thornmere",
      "place": "Thornwick"
    },
    {
      "id": 31,
      "kind": "Person",
      "person": "Clerk",
      "title": "A tithe clerk",
      "realm": "Thornmere",
      "place": "Thornwick"
    },
    {
      "id": 32,
      "kind": "Archive",
      "person": "None",
      "title": "Journeyman & Vale, Factors",
      "realm": "Thornmere",
      "place": "Thornwick"
    },
    {
      "id": 33,
      "kind": "Person",
      "person": "Matthew",
      "title": "Matthew",
      "realm": "Thornmere",
      "place": "Thornwick"
    },
    {
      "id": 34,
      "kind": "Loom",
      "person": "None",
      "title": "The Inscription Loom",
      "realm": "Thornmere",
      "place": "Thornwick"
    },
    {
      "id": 35,
      "kind": "Person",
      "person": "ThornwickFolk",
      "title": "A loom apprentice",
      "realm": "Thornmere",
      "place": "Thornwick"
    },
    {
      "id": 36,
      "kind": "Person",
      "person": "GateCuff",
      "title": "A Red Cuff at the gate",
      "realm": "Thornmere",
      "place": "Thornwick"
    },
    {
      "id": 37,
      "kind": "Person",
      "person": "Dyer",
      "title": "A madder dyer",
      "realm": "Thornmere",
      "place": "Thornwick"
    },
    {
      "id": 38,
      "kind": "Person",
      "person": "Dyer",
      "title": "A woad dyer",
      "realm": "Thornmere",
      "place": "Thornwick"
    },
    {
      "id": 39,
      "kind": "Person",
      "person": "ThornwickVendor",
      "title": "Cloth Merchant",
      "realm": "Thornmere",
      "place": "Thornwick",
      "shop": "TOLLY'S CART"
    },
    {
      "id": 40,
      "kind": "Cabinet",
      "person": "None",
      "title": "The expulsion archive",
      "realm": "Cloister",
      "place": "The Cloister of Looms"
    },
    {
      "id": 41,
      "kind": "Cabinet",
      "person": "None",
      "title": "DECEASED - TRANSFERRED",
      "realm": "RecordsCellar",
      "place": "Saint Orra's: Records Cellar"
    },
    {
      "id": 42,
      "kind": "Person",
      "person": "Corvin",
      "title": "Corvin Hale",
      "realm": "SouthWingDeep",
      "place": "The South Wing, lower wards"
    },
    {
      "id": 43,
      "kind": "Socket",
      "person": "None",
      "title": "The relay socket",
      "realm": "RelayChapel",
      "place": "The Relay Chapel"
    },
    {
      "id": 44,
      "kind": "Frame",
      "person": "None",
      "title": "A bound patient",
      "realm": "RelayChapel",
      "place": "The Relay Chapel"
    }
  ],
  "items": [
    {
      "id": "RuneCleave",
      "name": "Cleave Rune",
      "detail": "150% weapon melee arc",
      "gear": "None",
      "price": 180,
      "quest": false
    },
    {
      "id": "RuneThrust",
      "name": "Thrust Rune",
      "detail": "Dash strike, 120% weapon",
      "gear": "None",
      "price": 200,
      "quest": false
    },
    {
      "id": "RuneWarCry",
      "name": "War Cry Rune",
      "detail": "2x damage for 8.0s",
      "gear": "None",
      "price": 260,
      "quest": false
    },
    {
      "id": "MarrasThimble",
      "name": "Marra's Thimble",
      "detail": "Defense 6, Strength 3",
      "gear": "Ring",
      "price": 420,
      "quest": false
    },
    {
      "id": "BlackHoney",
      "name": "Black Honey",
      "detail": "Thick and black. Apothecaries pay well",
      "gear": "None",
      "price": 120,
      "quest": false
    },
    {
      "id": "JessasWaterwalkers",
      "name": "Jessa's Waterwalkers",
      "detail": "Defense 4, Speed 15%",
      "gear": "Feet",
      "price": 450,
      "quest": false
    },
    {
      "id": "GreyKey",
      "name": "Grey Ring",
      "detail": "Opens what the Tithe keeps shut",
      "gear": "None",
      "price": 10,
      "quest": true
    },
    {
      "id": "RuneSummonCrows",
      "name": "Crows Rune",
      "detail": "1 crow (+1 per 2 runes)",
      "gear": "None",
      "price": 240,
      "quest": false
    },
    {
      "id": "MardrasRingShards",
      "name": "Mardra's Ring Shards",
      "detail": "Heal 2 per melee hit",
      "gear": "Neck",
      "price": 600,
      "quest": false
    },
    {
      "id": "BlackFeather",
      "name": "Black Feather",
      "detail": "Edda's ravens trade for these",
      "gear": "None",
      "price": 0,
      "quest": false
    },
    {
      "id": "EddasQuillCharm",
      "name": "Edda's Quill Charm",
      "detail": "Health 15, Defense 3",
      "gear": "Neck",
      "price": 400,
      "quest": false
    },
    {
      "id": "TitheLedger",
      "name": "The Tithe Ledger",
      "detail": "Codes like C-R17 are people",
      "gear": "None",
      "price": 0,
      "quest": true
    },
    {
      "id": "SwanboneBuckler",
      "name": "Swanbone Buckler",
      "detail": "Defense 11, Cold resist 10%",
      "gear": "Shield",
      "price": 520,
      "quest": false
    },
    {
      "id": "BentQuarrel",
      "name": "The Bent Quarrel",
      "detail": "Improved?",
      "gear": "None",
      "price": 0,
      "quest": true
    },
    {
      "id": "LisesFile",
      "name": "Lise's File",
      "detail": "L. Hobb. She agreed to it",
      "gear": "None",
      "price": 0,
      "quest": true
    },
    {
      "id": "LawsOfWeaving",
      "name": "Laws of Weaving",
      "detail": "No inscription without consent",
      "gear": "None",
      "price": 0,
      "quest": true
    },
    {
      "id": "RuneThread",
      "name": "Weaving Thread",
      "detail": "Weave with a blank rune",
      "gear": "None",
      "price": 20,
      "quest": false
    },
    {
      "id": "BlankRune",
      "name": "Blank Rune",
      "detail": "Weave with thread at the loom",
      "gear": "None",
      "price": 90,
      "quest": false
    },
    {
      "id": "HospiceKey",
      "name": "Hospice Key",
      "detail": "Opens the south wing",
      "gear": "None",
      "price": 0,
      "quest": true
    },
    {
      "id": "CarminesQuill",
      "name": "Carmine's Quill",
      "detail": "Strength 6, Agility 6",
      "gear": "Shield",
      "price": 760,
      "quest": false
    }
  ],
  "steps": 40
};
