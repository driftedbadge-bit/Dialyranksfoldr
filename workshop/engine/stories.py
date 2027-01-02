"""Original 'What if' horror stories, Part 1. Text chunks split by |, *word* = highlighted."""

KITCHEN = dict(
    slug="01-mom-at-the-table", title="Come Sit", place="Your kitchen", clock="3:12", date="Tuesday, December 9", amb="bedroom",
    choice=(("RUN", "run"), ("SIT", "chair")),
    shots=[
        dict(scene="kitchen", hook="3:12 AM. Your mom's on a plane. But she's in your kitchen.", card="MOM'S ON A PLANE",
             cam=[1.25, 1.45, 0.5, 0.5], fx=["flicker"], sfx=["riser"], p=dict(emo="scared")),
        dict(scene="kitchen", text="You go downstairs | for *water.*", cam=[1.0, 1.06, 0.5, 0.56], p=dict(emo="calm")),
        dict(scene="kitchen", text="Mom is sitting | at the *kitchen table.*", cam=[1.06, 1.18, 0.5, 0.53]),
        dict(scene="kitchen", text="In the *dark.*", cam=[1.18, 1.26, 0.5, 0.51], fx=["flicker"]),
        dict(scene="kitchen", say="Can't sleep, sweetie?", cam=[1.45, 1.6, 0.49, 0.47]),
        dict(scene="phone", text="Then your | phone | *buzzes.*", sfx=["buzz"], p=dict(buzz=[1, 0], msgs=[("Mom", "Landed safe! Back Sunday. Love you")])),
        dict(scene="phone", text="It's *Mom.* | She's on a | *business trip.*", sfx=["ping"],
             p=dict(mode="chat", contact="Mom", stamp="Today 3:11 AM", msgs=[("in", "Landed safe!!"), ("in", "Back Sunday. Love you. Don't forget to lock up")])),
        dict(scene="black", text="So who | is at the *table?*", sfx=["riser"], hold=0.6),
        dict(scene="kitchen", text="Her head | *turns.* | All the way | *around.*", cam=[1.4, 1.62, 0.49, 0.45], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(face=1, grin=[0, 0.4])),
        dict(scene="face", say="Come sit with me, sweetie.", cam=[1.0, 1.12, 0.5, 0.45], p=dict(grin=1)),
        dict(scene="kitchen", text="It *stands up.* | And it keeps | *standing.*", cam=[1.0, 1.0, 0.5, [0.52, 0.34]], sfx=["riser"],
             p=dict(seated=False, my=1760, stretch=[0, 1], face=1, grin=1, emo="scared")),
        dict(scene="herohead", text="The stairs | are *behind* you. | The chair | is *in front* of you.", p=dict(emo="scared", look=(-0.6, 0.0))),
        dict(scene="face", say="Sit.", cam=[1.0, 1.3, 0.5, 0.43], fx=["red"], sfx=["sting"], p=dict(grin=1, glow=1), hold=0.6),
    ])

SLEEPOVER = dict(
    slug="02-sleepover", title="Sleepover", place="Your room", clock="2:47", date="Saturday, December 13", amb="bedroom",
    choice=(("LOOK", "eye"), ("HIDE", "hide")),
    shots=[
        dict(scene="bedroom", hook="Your friend Jay can't come tonight. But someone's in his sleeping bag.", card="JAY CANCELLED. SO WHO'S THIS?",
             cam=[1.3, 1.5, 0.62, 0.76], sfx=["riser"], p=dict(rise=0.15)),
        dict(scene="bedroom", text="Your best friend *Jay* | is sleeping over.", cam=[1.0, 1.06, 0.5, 0.62]),
        dict(scene="bedroom", say="Hey... you awake?", cam=[1.4, 1.55, 0.6, 0.76]),
        dict(scene="phone", text="Your phone | *buzzes.*", sfx=["buzz"], p=dict(buzz=[1, 0], msgs=[("Jay", "bro my mom said no. can't come tonight, sorry")])),
        dict(scene="phone", text="A text | from *Jay.* | Sent at | *9:02 PM.*", sfx=["ping"],
             p=dict(mode="chat", contact="Jay", stamp="Yesterday 9:02 PM", msgs=[("in", "bro my mom said no"), ("in", "can't come tonight, sorry")])),
        dict(scene="black", text="So who | is in the | *sleeping bag?*", sfx=["riser"], hold=0.6),
        dict(scene="bedroom", text="The bag | *sits up.*", cam=[1.2, 1.35, 0.6, 0.72], flash=True, fx=["shake"], sfx=["sting"], p=dict(rise=[0, 1])),
        dict(scene="bedroom", text="It has | *Jay's hair.* | But that's | *not his face.*", cam=[1.55, 1.75, 0.5, 0.66], p=dict(rise=1, face=1, grin=[0, 1])),
        dict(scene="face", say="I know you're awake.", cam=[1.0, 1.12, 0.5, 0.45], p=dict(grin=1)),
        dict(scene="herohead", text="It's *between* you | and the *door.*", p=dict(emo="scared", look=(0.6, 0.2))),
        dict(scene="face", say="Just look at me.", cam=[1.0, 1.3, 0.5, 0.43], fx=["red"], sfx=["sting"], p=dict(grin=1, glow=1), hold=0.6),
    ])

KNOCK = dict(
    slug="03-secret-knock", title="Secret Knock", place="Front door", clock="1:13", date="Friday, December 12", amb="bedroom",
    choice=(("OPEN", "door"), ("HIDE", "hide")),
    shots=[
        dict(scene="hall", hook="Only your dad knows the secret knock. And he's still at work.", card="ONLY DAD KNOWS THIS KNOCK",
             cam=[1.15, 1.3, 0.55, 0.55], fx=["shake"], sfx=["knock"], p=dict(knock=1, emo="scared")),
        dict(scene="hall", text="Three knocks. | Then *two.*", cam=[1.0, 1.06, 0.5, 0.56], sfx=["knock"], p=dict(knock=1)),
        dict(scene="hall", say="Hey kiddo, I forgot my keys.", cam=[1.35, 1.5, 0.5, 0.45]),
        dict(scene="hall", text="You run | to the *door.*", cam=[1.1, 1.2, [0.4, 0.48], 0.6], p=dict(hx=[300, 560], pose="run")),
        dict(scene="phone", text="Then your | phone | *buzzes.*", sfx=["buzz"], p=dict(buzz=[1, 0], msgs=[("Dad", "Stuck at work till 6. Do NOT open the door tonight.")])),
        dict(scene="phone", text="It's *Dad.* | He's still | *at work.*", sfx=["ping"],
             p=dict(mode="chat", contact="Dad", stamp="Today 1:11 AM", msgs=[("in", "Stuck at work till 6"), ("in", "Do NOT open the door tonight. Not for anyone.")])),
        dict(scene="black", text="So who | is *knocking?*", sfx=["riser"], hold=0.6),
        dict(scene="peephole", text="You look | through the | *peephole.*", cam=[1.0, 1.08, 0.5, 0.45], p=dict(smile=0.15)),
        dict(scene="peephole", text="It's *Dad.* | He's *smiling.* | Too *wide.*", cam=[1.08, 1.2, 0.5, 0.45], fx=["flicker"], sfx=["sting"], p=dict(smile=[0.15, 1])),
        dict(scene="peephole", say="Open the door, kiddo.", cam=[1.1, 1.2, 0.5, 0.45], p=dict(smile=1, press=[0, 0.45])),
        dict(scene="peephole", text="His face | presses | *against the glass.*", cam=[1.2, 1.35, 0.5, 0.45], flash=True, sfx=["sting"], p=dict(smile=1, press=[0.45, 1])),
        dict(scene="herohead", text="He can't | *see* you. | But he *knows* | you're there.", p=dict(emo="scared", look=(0.0, -0.2))),
        dict(scene="peephole", say="I can hear you breathing.", cam=[1.25, 1.4, 0.5, 0.45], fx=["red"], p=dict(smile=1, press=1), hold=0.6),
    ])

GIFT = dict(
    slug="04-extra-gift", title="The Extra Gift", place="Living room", clock="2:40", date="Thursday, December 24", amb="bedroom", end=8.5,
    choice=(("RUN", "run"), ("HIDE", "hide"), ("SIT ON IT", "hand"), ("OPEN IT", "gift")),
    shots=[
        dict(scene="living", hook="2:40 AM, Christmas Eve. One gift has your name and no sender.", card="ONE GIFT. NO SENDER.",
             cam=[1.2, 1.4, 0.66, 0.74], sfx=["riser"], p=dict(breathe=0.3, emo="scared")),
        dict(scene="living", text="Everyone | is *asleep.* | You sneak down | to *count presents.*", cam=[1.0, 1.06, 0.5, 0.56], p=dict(emo="calm")),
        dict(scene="living", text="There's | *one extra.* | The tag | says | *your name.*", cam=[1.1, 1.7, 0.72, 0.75], p=dict(emo="calm")),
        dict(scene="living", text="You pick it up. | The tape | is on the *inside.*", cam=[1.4, 1.6, 0.68, 0.76], p=dict(emo="scared")),
        dict(scene="black", text="Someone | wrapped it | *from inside.*", sfx=["riser"], hold=0.6),
        dict(scene="living", text="The box | *breathes.*", cam=[1.35, 1.55, 0.68, 0.76], flash=True, fx=["shake"], sfx=["sting"], p=dict(breathe=1, emo="scared")),
        dict(scene="living", text="The lid | *lifts.* | Just an | *inch.*", cam=[1.55, 1.8, 0.69, 0.77], fx=["flicker"], p=dict(breathe=1, lid=[0, 1], eyes=[0, 1], emo="scared")),
        dict(scene="living", say="I've been in here all year.", cam=[1.8, 1.9, 0.69, 0.77], p=dict(breathe=1, lid=1, eyes=1, emo="scared")),
        dict(scene="living", text="The tree lights | go *out.* | One | by *one.*", cam=[1.0, 1.1, 0.45, 0.5], sfx=["riser"], p=dict(lid=1, eyes=1, lights=[1, 0.1], emo="scared")),
        dict(scene="face", say="Unwrap me.", cam=[1.0, 1.3, 0.5, 0.43], fx=["red"], sfx=["sting"], p=dict(grin=1, glow=1), hold=0.6),
    ])

PRINTS = dict(
    slug="05-footprints", title="Footprints", place="Snowed-in cabin", clock="12:04", date="Sunday, December 20", amb="bedroom",
    choice=(("UPSTAIRS", "eye"), ("OUTSIDE", "run")),
    shots=[
        dict(scene="snowyard", hook="No one lives out here. Still, 12 bare footprints stop at your door.", card="12 FOOTPRINTS. NONE LEAVE.",
             cam=[1.05, 1.3, 0.55, 0.6], sfx=["riser"], p=dict(prints=[0.3, 1])),
        dict(scene="snowyard", text="You're *snowed in.* | The nearest road | is *nine miles* away.", cam=[1.0, 1.05, 0.5, 0.5]),
        dict(scene="snowyard", text="The prints | come out | of the *woods.*", cam=[1.35, 1.5, 0.2, 0.46]),
        dict(scene="snowyard", text="They're | *barefoot.*", cam=[1.6, 1.8, 0.66, 0.64], sfx=["sting"]),
        dict(scene="black", text="They walk *in.* | They never | walk *out.*", sfx=["riser"], hold=0.5),
        dict(scene="hall", text="You check | the front door. | It's *unlocked.*", cam=[1.1, 1.2, 0.55, 0.6], p=dict(hx=1020, emo="scared")),
        dict(scene="hall", text="Wet footprints | cross the floor | and go *up the stairs.*", cam=[1.15, 1.35, 0.3, 0.62], p=dict(wet=[0, 1], hx=1020, emo="scared")),
        dict(scene="herohead", text="The water | is still | *warm.*", sfx=["sting"], p=dict(emo="scared", look=(-0.6, -0.3))),
        dict(scene="hall", say="Your feet must be cold.", cam=[1.3, 1.55, 0.14, 0.42], p=dict(wet=1, watch=[0, 1], hx=1020, emo="scared")),
        dict(scene="hall", text="Something | is sitting | on the *top step.*", cam=[1.5, 1.7, 0.1, 0.4], fx=["flicker"], flash=True, sfx=["sting"], p=dict(wet=1, watch=1, hx=1020)),
        dict(scene="face", say="Come up. I'll warm them.", cam=[1.0, 1.3, 0.5, 0.43], fx=["red"], sfx=["sting"], p=dict(grin=1, glow=1), hold=0.6),
    ])

ALERT = dict(
    slug="06-emergency-alert", title="Emergency Alert", place="Living room", clock="3:33", date="Wednesday, December 16", amb="bedroom",
    choice=(("TURN", "eye"), ("FREEZE", "hide")),
    shots=[
        dict(scene="tv", hook="Don't turn around. The TV is showing what's behind you.", card="DON'T TURN AROUND",
             cam=[1.1, 1.25, 0.6, 0.44], fx=["flicker"], sfx=["riser"], p=dict(mode="cam", show=0.75, grin=0.6)),
        dict(scene="tvroom", text="The TV | turns on | by *itself.*", cam=[1.0, 1.08, 0.5, 0.52], sfx=["buzz"], p=dict(mode="static", emo="calm")),
        dict(scene="tv", text="An *emergency alert.* | Stay inside. | Lock your doors.", cam=[1.0, 1.05, 0.5, 0.46],
             p=dict(mode="alert", lines=("STAY INSIDE", "LOCK ALL DOORS", "!DO NOT ANSWER"))),
        dict(scene="tv", text="Then it shows | *your address.* | Just *yours.*", cam=[1.05, 1.12, 0.5, 0.46], sfx=["sting"],
             p=dict(mode="alert", lines=("THIS ALERT IS FOR", "!ONE HOUSE ONLY"), addr="14 HOLLOW CREEK RD")),
        dict(scene="black", text="Why is it | only | *your house?*", sfx=["riser"], hold=0.5),
        dict(scene="tv", text="The screen cuts | to a *live camera.* | It's your | *living room.*", cam=[1.0, 1.06, 0.5, 0.46], fx=["flicker"],
             p=dict(mode="cam", show=0.0)),
        dict(scene="tv", text="That's *your couch.* | That's the | back of *your head.*", cam=[1.06, 1.14, 0.52, 0.48], p=dict(mode="cam", show=0.0)),
        dict(scene="tv", text="And *something* | is standing | *right behind you.*", cam=[1.14, 1.3, 0.6, 0.42], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(mode="cam", show=[0, 1], grin=[0.2, 1])),
        dict(scene="herohead", text="You feel it | *breathing* | on your neck.", p=dict(emo="scared", look=(0.0, 0.3))),
        dict(scene="tv", text="The alert | *changes.*", cam=[1.0, 1.08, 0.5, 0.46], sfx=["buzz"], p=dict(mode="alert", lines=("!DO NOT TURN AROUND", "IT ONLY NEEDS", "YOU TO LOOK"))),
        dict(scene="face", say="Turn around. I want to see you.", cam=[1.0, 1.3, 0.5, 0.43], fx=["red"], sfx=["sting"], p=dict(grin=1, glow=1), hold=0.6),
    ])

KNOCK2 = dict(
    slug="03-secret-knock", part=2, title="Secret Knock", place="Under the stairs", clock="1:19", date="Friday, December 12", amb="bedroom",
    choice=(("KNOCK", "hand"), ("SILENT", "hide")),
    shots=[
        dict(scene="understairs", hook="You voted hide. But it still did Dad's knock, right above your head.", card="IT KNOCKED ABOVE YOUR HEAD",
             cam=[1.15, 1.3, 0.35, 0.7], fx=["shake"], sfx=["knock"], p=dict(look=(0.1, -0.7))),
        dict(scene="understairs", text="You hid | *under the stairs.* | The knocking | *stopped.*", cam=[1.0, 1.06, 0.5, 0.55], p=dict(look=(0.5, -0.1))),
        dict(scene="understairs", text="Then the lock | *clicks.*", cam=[1.1, 1.25, 0.5, 0.5], sfx=["sting"], p=dict(door=[0, 0.12], look=(0.6, -0.2))),
        dict(scene="black", text="He *forgot* | his keys.", sfx=["riser"], hold=0.5),
        dict(scene="understairs", text="The door | *swings open.*", cam=[1.0, 1.1, 0.5, 0.5], p=dict(door=[0.12, 1], look=(0.6, -0.2))),
        dict(scene="understairs", text="The porch light | is *behind* it. | You can't | see its *face.*", cam=[1.1, 1.3, 0.5, 0.48],
             fx=["flicker"], p=dict(door=1, mim=1, mx=675, my=1780, ms=1.3, look=(0.6, -0.2))),
        dict(scene="understairs", say="Kiddo? I'm home.", cam=[1.3, 1.45, 0.5, 0.42], p=dict(door=1, mim=1, mx=675, my=1780, ms=1.3)),
        dict(scene="understairs", text="It walks in. | Its steps | sound *wrong.*", cam=[1.05, 1.15, 0.45, 0.55], sfx=["knock"],
             p=dict(door=1, mim=1, mx=[675, 430], my=[1780, 1900], ms=[1.3, 1.6], look=(0.4, -0.2))),
        dict(scene="understairs", text="It stops | on the *stairs.* | Right over | *your head.*", cam=[1.1, 1.3, 0.3, 0.55],
             p=dict(door=1, mim=1, mx=[430, 260], my=1900, ms=1.6, stretch=[0, 0.25], look=(0.0, -0.6))),
        dict(scene="herohead", text="Three knocks. | Then *two.* | On the step | *above you.*", flash=True, fx=["shake"], sfx=["knock", "sting"],
             p=dict(emo="scared", look=(0.0, -0.7))),
        dict(scene="face", say="Found you, kiddo.", cam=[1.0, 1.15, 0.5, 0.45], p=dict(grin=1)),
        dict(scene="herohead", text="But Dad's knock | has an *answer.* | You knock *once.* | He knocks *once* back.", p=dict(emo="scared", look=(0.5, 0.0))),
        dict(scene="understairs", text="Only *you two* | know that part.", cam=[1.15, 1.35, 0.3, 0.5], p=dict(door=1, mim=1, mx=260, my=1900, ms=1.6, stretch=0.25, look=(0.0, -0.6))),
        dict(scene="face", say="Knock back, kiddo.", cam=[1.0, 1.3, 0.5, 0.43], fx=["red"], sfx=["sting"], p=dict(grin=1, glow=1), hold=0.6),
    ])

TAP = dict(
    slug="08-goodnight-tap", title="Goodnight Tap", place="Your room", clock="2:14", date="Thursday, December 10", amb="bedroom",
    choice=(("RUN", "run"), ("BLANKET", "hide")),
    shots=[
        dict(scene="closetroom", hook="Don't answer Mom's goodnight tap tonight. She's at work.", card="DON'T ANSWER THE GOODNIGHT TAP",
             cam=[1.2, 1.35, 0.5, 0.5], fx=["shake"], sfx=["knock"], p=dict(tap=1, emo="scared", look=(0.7, -0.2))),
        dict(scene="closetroom", text="Every night, | Mom taps | your door frame | *twice.*", cam=[1.0, 1.06, 0.6, 0.55],
             sfx=["knock"], p=dict(mom=1, tap=1, tx=1060, ty=1150, clk="9:55", look=(0.9, -0.1))),
        dict(scene="closetroom", text="*Night, bug.* | You say | *night, Mom.*", cam=[1.06, 1.16, 0.7, 0.52], p=dict(mom=1, clk="9:55", look=(0.9, -0.1))),
        dict(scene="closetroom", text="Then she leaves | for her | *night shift.*", cam=[1.0, 1.05, 0.55, 0.55], p=dict(mom=[1, 0], clk="9:58", dim=[0, 90])),
        dict(scene="black", text="*2:14 AM.*", sfx=["riser"], hold=0.4),
        dict(scene="closetroom", text="*Tap.* | *Tap.*", cam=[1.15, 1.25, 0.5, 0.5], fx=["shake"], sfx=["knock"], p=dict(tap=1, dim=90, emo="scared")),
        dict(scene="closetroom", text="It's not | the door. | It's your | *closet.*", cam=[1.25, 1.45, 0.48, 0.47], p=dict(dim=90, emo="scared", look=(0.6, -0.3))),
        dict(scene="closetroom", say="Night, bug.", cam=[1.45, 1.6, 0.48, 0.45], fx=["flicker"], p=dict(dim=90, gap=[0, 0.42], emo="scared")),
        dict(scene="closetroom", text="Two *eyes.* | Up *high.* | Way higher | than *Mom.*", cam=[1.55, 1.85, 0.5, 0.42], sfx=["sting"],
             p=dict(dim=70, gap=0.42, eyes=[0, 1], tall=2.2)),
        dict(scene="closetroom", text="*Long fingers* | curl around | the *door.*", cam=[1.5, 1.7, 0.48, 0.48], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(dim=70, gap=0.42, eyes=1, tall=2.2, fingers=[0, 1])),
        dict(scene="herohead", text="Mom taps *twice.* | Always | *twice.*", p=dict(emo="scared", look=(0.6, -0.2))),
        dict(scene="closetroom", text="It taps | a *third* time.", cam=[1.3, 1.45, 0.48, 0.5], fx=["shake", "red"], sfx=["knock", "sting"],
             p=dict(dim=70, gap=0.42, eyes=1, tall=2.2, fingers=1, tap=1, tx=600, ty=1160, emo="scared")),
        dict(scene="face", say="Say it back, bug.", cam=[1.0, 1.15, 0.5, 0.45], p=dict(grin=1)),
        dict(scene="herohead", text="Your door is | *past* the closet. | The blanket | is *right here.*", p=dict(emo="scared", look=(0.7, 0.0))),
        dict(scene="face", say="Night, bug.", cam=[1.0, 1.3, 0.5, 0.43], fx=["red"], sfx=["sting"], p=dict(grin=1, glow=1), hold=0.6),
    ])

CODE = dict(
    slug="09-code-word", style="noir", title="Code Word", amb="bedroom",
    choice=(("OPEN", "door"), ("RUN", "run")),
    shots=[
        dict(scene="frontdoor", hook="3 AM. Only your family knows the code word. But it's outside saying it.", card="IT KNOWS THE CODE WORD",
             cam=[1.15, 1.3, 0.5, 0.62], fx=["shake"], sfx=["knock"], p=dict(feet=1, knock=1)),
        dict(scene="bedroom", text="Your family has a *code word.*", cam=[1.0, 1.08, 0.5, 0.55], p=dict(snow=True, leak=0.6)),
        dict(scene="kitchen", text="Mom picked it when you were *six.*", cam=[1.05, 1.15, 0.5, 0.5], p=dict(figure=0, fridge=0.7)),
        dict(scene="hall", text="If a stranger ever comes for you, they *have* to say it.", cam=[1.0, 1.12, 0.5, 0.5], p=dict(end_open=0.0, lamp=0.8)),
        dict(scene="black", text="*3:04 AM.*", sfx=["riser"], hold=0.3),
        dict(scene="bedroom", text="Something taps on your *window.*", cam=[1.6, 1.9, 0.76, 0.36], sfx=["knock"], p=dict(snow=True, leak=0.3)),
        dict(scene="bedroom", say="Marigold.", cam=[1.9, 2.1, 0.76, 0.36], p=dict(snow=True, leak=0.3, win_figure=[0, 0.6], win_close=0.2)),
        dict(scene="eye", text="That's the *code word.* In your little brother's *voice.*", cam=[1.0, 1.1, 0.5, 0.48], p=dict(dilate=[0.3, 1.0])),
        dict(scene="hall", text="But his room is right across the hall.", cam=[1.0, 1.1, 0.5, 0.5], p=dict(end_open=0.0, lamp=0.6, flicker=1)),
        dict(scene="hall", text="His door is *open.* His bed is *empty.*", cam=[1.1, 1.35, 0.5, 0.48], fx=["flicker"], p=dict(end_open=[0, 1], light=(255, 190, 120), lamp=0.5, flicker=1)),
        dict(scene="bedroom", text="The thing at the window is wearing *his pajamas.*", cam=[1.8, 2.2, 0.76, 0.38], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(snow=True, leak=0.3, win_figure=1, win_close=[0.35, 0.9], win_grin=[0, 0.8])),
        dict(scene="face", say="Marigold. Let me in.", cam=[1.0, 1.15, 0.5, 0.45], p=dict(grin=[0.2, 1], eyes=1)),
        dict(scene="eye", text="It's *smiling.* Like it knows you know.", cam=[1.1, 1.3, 0.5, 0.48], p=dict(dilate=1, reflect=[0, 1])),
        dict(scene="bedroom", text="Your brother might be out there. Or it might *be* out there.", cam=[1.0, 1.15, 0.55, 0.5], fx=["red"],
             p=dict(snow=True, leak=0.3, win_figure=1, win_close=0.9, win_grin=0.8, door_open=0.25)),
        dict(scene="face", say="Open the window.", cam=[1.0, 1.3, 0.5, 0.43], fx=["red", "glitch"], sfx=["sting"], p=dict(grin=1, eyes=1), hold=0.5),
    ])

PAGE13 = dict(
    slug="10-page-thirteen", style="noir", title="Page 13", amb="bedroom",
    choice=(("BRING IT", "hand"), ("STAY", "sleep")),
    shots=[
        dict(scene="monitor", hook="Don't trust the baby monitor tonight. It's reading page 13.", card="PAGE 13 DOESN'T EXIST",
             cam=[1.15, 1.35, 0.5, 0.42], fx=["shake"], sfx=["buzz"], p=dict(talk=1, fig=0, clock="02:17 AM")),
        dict(scene="book", text="Every night, Dad reads your baby sister the *same* book.", cam=[1.0, 1.12, 0.5, 0.55], p=dict(page=6)),
        dict(scene="book", text="It ends on page *12.*", cam=[1.2, 1.45, 0.72, 0.66], p=dict(page=12, end=1)),
        dict(scene="book", text="He *always* stops there.", cam=[1.0, 1.1, 0.5, 0.6], p=dict(page=12, end=1, hand=[0, 1])),
        dict(scene="bedroom", text="And after dinner, you hid that book under *your* pillow.", cam=[1.3, 1.5, 0.25, 0.72], p=dict(lamp=0.8, leak=0.6)),
        dict(scene="black", text="*2:17 AM.*", sfx=["riser"], hold=0.3),
        dict(scene="bedroom", text="The baby monitor on your nightstand *crackles.*", cam=[1.5, 1.8, 0.82, 0.68], sfx=["buzz"], p=dict(lamp=0.25, leak=0.3)),
        dict(scene="monitor", say="Page thirteen.", cam=[1.0, 1.15, 0.5, 0.45], p=dict(talk=1, fig=0)),
        dict(scene="monitor", text="That's Dad's *voice.*", cam=[1.15, 1.3, 0.5, 0.4], p=dict(talk=[1, 0.3], fig=0)),
        dict(scene="bedroom", text="But the book is under *your* head.", cam=[1.6, 1.9, 0.2, 0.72], p=dict(lamp=0.25, leak=0.3)),
        dict(scene="monitor", text="On the screen, something *tall* is bent over her crib.", cam=[1.6, 2.0, 0.5, 0.42], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(talk=0.4, fig=[0.3, 1], rock=0.5)),
        dict(scene="monitor", text="It's *rocking* her. Slowly.", cam=[1.9, 2.1, 0.52, 0.4], p=dict(fig=1, rock=1)),
        dict(scene="monitor", text="Then it *looks up.*", cam=[2.0, 2.3, 0.55, 0.38], fx=["shake"], sfx=["sting"], p=dict(fig=1, look=[0, 1], rock=0.3)),
        dict(scene="monitor", text="Right into the *camera.*", cam=[2.5, 2.8, 0.55, 0.34], flash=True, fx=["shake", "red"], sfx=["sting"],
             p=dict(fig=1, look=1, glitch=1)),
        dict(scene="face", say="Bring me the book.", cam=[1.0, 1.15, 0.5, 0.45], p=dict(grin=[0.2, 1], eyes=1)),
        dict(scene="hall", text="Her room is *three doors* down.", cam=[1.0, 1.15, 0.5, 0.5], fx=["flicker"], p=dict(end_open=[0, 0.3], lamp=0.5, flicker=1)),
        dict(scene="book", text="And the book is in *your* hands.", cam=[1.1, 1.3, 0.5, 0.55], p=dict(page=12, end=1, dark=0.7)),
        dict(scene="face", say="Page thirteen is about you.", cam=[1.0, 1.3, 0.5, 0.43], fx=["red", "glitch"], sfx=["sting"], p=dict(grin=1, glow=1), hold=0.5),
    ])

MIRROR = dict(
    slug="11-mirror-wave", style="noir", title="The Wave", amb="bedroom",
    choice=(("WAVE", "hand"), ("RUN", "run")),
    shots=[
        dict(scene="mirror", hook="11 PM. Your sister is still. Her reflection is waving.", card="HER REFLECTION WAVED FIRST",
             cam=[1.5, 1.7, 0.58, 0.4], fx=["shake"], sfx=["sting"], p=dict(sis_wave=1, ref_eyes=[0, 0.5])),
        dict(scene="hall", text="Every night, you and your little sister *brush your teeth* together.", cam=[1.0, 1.12, 0.5, 0.5], p=dict(end_open=0.4, lamp=0.9)),
        dict(scene="mirror", text="Then you both *wave goodnight* to the mirror.", cam=[1.0, 1.1, 0.5, 0.5], p=dict(wave=[0, 1])),
        dict(scene="mirror", text="It's *your* thing. Nobody else knows.", cam=[1.15, 1.25, 0.5, 0.45], p=dict(wave=[1, 0])),
        dict(scene="black", text="*Tonight.*", sfx=["riser"], hold=0.2),
        dict(scene="mirror", text="You wave. She waves.", cam=[1.1, 1.2, 0.5, 0.5], p=dict(wave=[0, 1])),
        dict(scene="mirror", text="You both put your hands *down.*", cam=[1.2, 1.3, 0.5, 0.45], p=dict(wave=[1, 0])),
        dict(scene="mirror", text="Her reflection *keeps waving.*", cam=[1.6, 1.9, 0.6, 0.4], flash=True, fx=["shake"], sfx=["sting"], p=dict(sis_wave=1)),
        dict(scene="mirror", text="Your sister's hands are *at her sides.*", cam=[1.3, 1.5, 0.68, 0.82], p=dict(sis_wave=1)),
        dict(scene="mirror", text="And her reflection is *smiling.*", cam=[2.0, 2.3, 0.6, 0.4], fx=["red"], p=dict(sis_wave=1, ref_eyes=[0, 1], ref_grin=[0, 1])),
        dict(scene="face", say="Your turn.", cam=[1.0, 1.15, 0.5, 0.45], p=dict(grin=[0.3, 1], eyes=1)),
        dict(scene="mirror", text="Your *own* reflection turns its head.", cam=[1.5, 1.7, 0.4, 0.4], p=dict(sis_wave=1, ref_eyes=1, ref_grin=1, you_still=[0, 1])),
        dict(scene="mirror", text="It's looking at *her.* Not at you.", cam=[1.6, 1.8, 0.5, 0.4], fx=["flicker"], p=dict(sis_wave=1, ref_eyes=1, ref_grin=1, you_still=1, flicker=1)),
        dict(scene="eye", text="Your sister *whispers.*", cam=[1.0, 1.1, 0.5, 0.48], p=dict(dilate=[0.4, 1])),
        dict(scene="mirror", say="Wave back. It's rude.", cam=[1.7, 2.0, 0.6, 0.4], fx=["shake", "red"], sfx=["sting"],
             p=dict(sis_wave=1, ref_eyes=1, ref_grin=1, lean=[0, 1], you_still=1, flicker=1)),
        dict(scene="face", say="Wave goodnight.", cam=[1.0, 1.3, 0.5, 0.43], fx=["red", "glitch"], sfx=["sting"], p=dict(grin=1, glow=1), hold=0.5),
    ])

HONKS = dict(
    slug="12-two-honks", style="noir", title="Two Honks", amb="bedroom", end=4.5,
    choice=(("WAKE DAD", "hand"), ("LIGHTS OFF", "bulb")),
    shots=[
        dict(scene="driveway", hook="Don't unlock the door for Dad's two honks tonight. He's upstairs.", card="DAD'S ALREADY HOME",
             cam=[1.25, 1.45, 0.5, 0.62], fx=["shake"], sfx=["honk"], p=dict(lights=1, honk=1)),
        dict(scene="driveway", text="Two honks means *Dad's home.*", cam=[1.0, 1.12, 0.5, 0.6], p=dict(lights=0.7, blink=1)),
        dict(scene="hall", text="But Dad got home at *ten.*", cam=[1.0, 1.12, 0.5, 0.5], p=dict(end_open=0.0, lamp=0.9)),
        dict(scene="hall", text="He's *snoring* down the hall.", cam=[1.2, 1.35, 0.5, 0.5], p=dict(end_open=0.0, lamp=0.5)),
        dict(scene="black", text="*1:12 AM.*", sfx=["honk"], hold=0.5),
        dict(scene="driveway", text="*His* car. Same dent.", cam=[1.1, 1.3, 0.5, 0.6], p=dict(lights=1, honk=0.6)),
        dict(scene="driveway", text="The driver's door *opens.*", cam=[1.3, 1.5, 0.4, 0.62], sfx=["creak"], p=dict(lights=1, door=[0, 1])),
        dict(scene="driveway", text="Something *tall* steps into the lights.", cam=[1.3, 1.55, 0.42, 0.68], p=dict(lights=1, door=1, figure=[0, 1])),
        dict(scene="driveway", text="It *waves* up at your window.", cam=[1.6, 1.85, 0.42, 0.62], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(lights=1, door=1, figure=1, wave=1, eyes=[0, 1])),
        dict(scene="face", say="Unlock it, bud.", cam=[1.0, 1.15, 0.5, 0.45], p=dict(grin=[0.2, 1], eyes=1)),
        dict(scene="hall", text="Down the hall, the snoring *stops.*", cam=[1.1, 1.3, 0.5, 0.5], fx=["flicker", "red"], sfx=["sting"], p=dict(end_open=[0, 0.25], lamp=0.4, flicker=1), hold=0.3),
    ])

CAROL = dict(
    slug="13-grandmas-carol", style="noir", title="Grandma's Carol", amb="bedroom", end=4.5,
    choice=(("OPEN IT", "door"), ("HUM BACK", "note")),
    shots=[
        dict(scene="giftcloset", hook="Don't hum back tonight. Grandma is asleep downstairs.", card="GRANDMA IS ASLEEP",
             cam=[1.2, 1.4, 0.5, 0.66], fx=["shake"], sfx=["hum"], p=dict(hum=1, feet=1)),
        dict(scene="stairview", text="Every Christmas, Grandma wraps presents in the *hall closet* at night.", cam=[1.0, 1.12, 0.55, 0.6], p=dict(closet_glow=0.8)),
        dict(scene="giftcloset", text="And she *hums* the same carol. Every year.", cam=[1.0, 1.1, 0.5, 0.6], sfx=["hum"], p=dict(hum=0.8)),
        dict(scene="giftcloset", text="If you're awake, you hum the next line *back.* That's your thing.", cam=[1.15, 1.3, 0.5, 0.72], p=dict(hum=0.4)),
        dict(scene="black", text="*2:06 AM.*", sfx=["riser"], hold=0.3),
        dict(scene="giftcloset", text="The humming *starts.*", cam=[1.3, 1.5, 0.5, 0.78], sfx=["hum"], p=dict(hum=1)),
        dict(scene="stairview", text="But Grandma is *asleep* on the couch.", cam=[1.3, 1.6, 0.62, 0.64], p=dict(closet_glow=1)),
        dict(scene="giftcloset", text="The humming is coming from *inside* the closet.", cam=[1.5, 1.8, 0.5, 0.78], fx=["shake"], sfx=["hum", "sting"], p=dict(hum=1, feet=[0, 1])),
        dict(scene="giftcloset", text="Then it stops. *Mid-line.*", cam=[1.8, 1.95, 0.5, 0.8], p=dict(hum=0, feet=1, dark=[0, 0.4])),
        dict(scene="giftcloset", text="It's *waiting* for you.", cam=[1.1, 1.25, 0.5, 0.65], fx=["flicker"], p=dict(feet=1, dark=0.4)),
        dict(scene="giftcloset", text="A gift tag *slides* under the door.", cam=[1.6, 2.0, 0.52, 0.86], flash=True, fx=["shake"], sfx=["sting"], p=dict(feet=1, tag=[0, 1], dark=0.3)),
        dict(scene="giftcloset", text="Your name. In Grandma's *handwriting.*", cam=[1.9, 2.1, 0.56, 0.95], p=dict(feet=1, tag=1, dark=0.3, tag_text="for you, love")),
        dict(scene="stairview", text="Downstairs, Grandma's eyes are *open.*", cam=[2.2, 2.6, 0.46, 0.63], fx=["shake", "red"], sfx=["sting"], p=dict(eyes=[0, 1], closet_glow=0.6)),
        dict(scene="stairview", text="She puts a finger to her *lips.*", cam=[2.6, 2.8, 0.47, 0.64], p=dict(eyes=1, shh=[0, 1], closet_glow=0.6)),
        dict(scene="giftcloset", say="Your turn, sweetheart.", cam=[1.3, 1.6, 0.5, 0.6], sfx=["hum"], p=dict(open=[0, 0.12], gap_eyes=[0, 1], grin=[0, 0.5], dark=0.3)),
        dict(scene="face", say="Hum it back.", cam=[1.0, 1.3, 0.5, 0.43], fx=["red", "glitch"], sfx=["sting"], p=dict(grin=1, glow=1), hold=0.5),
    ])

PORCH = dict(
    slug="14-porch-light", style="noir", title="Porch Light", amb="bedroom", end=4.5,
    choice=(("LIGHT ON", "bulb"), ("HIDE", "sleep")),
    shots=[
        dict(scene="porch", hook="Don't trust the porch light tonight. Grandpa's still not back.", card="GRANDPA'S NOT BACK",
             cam=[1.2, 1.4, 0.5, 0.82], fx=["shake"], sfx=["click"], p=dict(light=[1, 0], click=[0, 1])),
        dict(scene="porch", text="Every night at ten, Grandpa walks *Biscuit.*", cam=[1.0, 1.15, 0.3, 0.38], p=dict(light=1, walker=1)),
        dict(scene="porch", text="The porch light stays on till they're *back.*", cam=[1.05, 1.15, 0.5, 0.75], p=dict(light=1)),
        dict(scene="hall", text="Then he flips it off *himself.* Nobody else touches it.", cam=[1.0, 1.12, 0.5, 0.5], p=dict(end_open=0.0, lamp=0.9)),
        dict(scene="black", text="*11:40 PM.*", sfx=["click"], hold=0.4),
        dict(scene="porch", text="*Click.* The porch light goes off.", cam=[1.2, 1.35, 0.5, 0.8], sfx=["click"], p=dict(light=[1, 0], click=[0, 1])),
        dict(scene="hall", text="But you never heard the front *door.*", cam=[1.15, 1.3, 0.5, 0.5], p=dict(end_open=0.0, lamp=0.5)),
        dict(scene="porch", text="Then you see *Biscuit.*", cam=[1.2, 1.4, 0.68, 0.66], p=dict(light=0, dog=[0, 1], leash=1)),
        dict(scene="porch", text="Alone on the lawn. Leash *dragging.*", cam=[1.4, 1.6, 0.6, 0.66], p=dict(light=0, dog=1, leash=[0.3, 1])),
        dict(scene="porch", text="Staring up at the *house.*", cam=[1.6, 1.8, 0.7, 0.66], p=dict(light=0, dog=1, leash=1, dog_eyes=[0, 1], stare=1)),
        dict(scene="porch", text="Then he starts to *growl.*", cam=[1.7, 2.0, 0.68, 0.7], flash=True, fx=["shake"], sfx=["growl", "sting"],
             p=dict(light=0, dog=1, leash=1, dog_eyes=1, stare=1, growl=[0, 1], close=[0, 0.6])),
        dict(scene="porch", text="Not at the yard. At *your* window.", cam=[2.0, 2.3, 0.68, 0.68], fx=["shake"], sfx=["growl"],
             p=dict(light=0, dog=1, leash=1, dog_eyes=1, stare=1, growl=1, close=0.6)),
        dict(scene="hall", text="Behind you, a voice from the *dark* hall.", cam=[1.2, 1.45, 0.5, 0.5], fx=["flicker"], sfx=["steps"],
             p=dict(end_open=[0, 0.4], lamp=0.3, flicker=1, figure=[0, 1], dist=[0.2, 0.5], eyes=[0, 1])),
        dict(scene="face", say="Lights out, kiddo.", cam=[1.0, 1.2, 0.5, 0.45], p=dict(grin=[0, 0.6], eyes=1)),
        dict(scene="face", say="Come away from the window.", cam=[1.2, 1.4, 0.5, 0.43], fx=["red", "glitch"], sfx=["sting"], p=dict(grin=1, glow=1), hold=0.5),
    ])

HONKS2 = dict(
    slug="12-two-honks", part=2, style="noir", title="Two Honks", amb="bedroom", end=4.5,
    choice=(("HIDE", "hide"), ("RUN", "door")),
    shots=[
        dict(scene="bedroom", hook="Don't trust the snoring. You woke Dad at 1:14 AM.", card="DAD'S AWAKE. WHO'S SNORING?",
             cam=[1.35, 1.55, 0.33, 0.38], fx=["shake"], sfx=["snore"], p=dict(lamp=1, closet=0.3, closet_eyes=0.8, door_open=0.4)),
        dict(scene="hall", text="You voted *wake Dad.* So you ran.", cam=[1.0, 1.2, 0.5, 0.5], sfx=["steps"], p=dict(end_open=[0.1, 0.7], lamp=0.6)),
        dict(scene="bedroom", text="You shook him. His eyes *opened.*", cam=[1.25, 1.45, 0.25, 0.74], p=dict(lamp=[0.3, 1], door_open=0.4)),
        dict(scene="black", text="But the snoring *kept going.*", sfx=["snore"], hold=0.6),
        dict(scene="bedroom", text="From *his closet.*", cam=[1.4, 1.75, 0.33, 0.6], sfx=["snore"], p=dict(lamp=0.8, closet=[0.2, 0.45], door_open=0.4)),
        dict(scene="bedroom", say="It's been practicing me.", cam=[1.2, 1.35, 0.3, 0.72], p=dict(lamp=0.6, closet=0.45, door_open=0.4)),
        dict(scene="driveway", text="Outside, *two honks.*", cam=[1.1, 1.3, 0.5, 0.6], fx=["shake"], sfx=["honk"], p=dict(lights=1, honk=1, door=1)),
        dict(scene="driveway", text="The tall thing is *gone.*", cam=[1.3, 1.6, 0.42, 0.66], p=dict(lights=1, door=1, figure=0)),
        dict(scene="frontdoor", text="Downstairs, the front door *unlocks.*", cam=[1.1, 1.3, 0.45, 0.6], sfx=["lock"], p=dict(feet=1, peep=0.2)),
        dict(scene="bedroom", text="And the snoring *stops.*", cam=[1.6, 1.9, 0.33, 0.6], flash=True, fx=["shake", "red"], sfx=["sting"],
             p=dict(lamp=0.4, closet=0.45, closet_eyes=[0, 1], grin=[0, 0.6], door_open=0.4)),
        dict(scene="face", say="Bud? I'm home.", cam=[1.0, 1.3, 0.5, 0.43], fx=["red", "glitch"], sfx=["sting"], p=dict(grin=1, glow=1), hold=0.5),
    ])

# Reel 16 - trend slot: "5 stages of ..." countdown format (template: shot key stage="N|WORD", story key pill=...)
WHISTLE = dict(
    slug="16-moms-whistle", style="noir", title="Mom's Whistle", amb="bedroom", end=4.5, pill="5 STAGES",
    choice=(("GO UP", "run"), ("STAY", "sleep")),
    shots=[
        dict(scene="stairs", hook="Don't whistle back. 5 stages of Mom's whistle at 3 AM.", card="5 STAGES OF MOM'S WHISTLE",
             cam=[1.15, 1.35, 0.5, 0.3], fx=["shake"], sfx=["whistle"], p=dict(figure=1, eyes=[0.3, 1], step=0.1, top_light=0.25, fh=270)),
        dict(scene="stairs", text="Every night, Mom whistles *twice* from the top of the stairs.", cam=[1.0, 1.15, 0.5, 0.45], sfx=["whistle"], p=dict(top_light=1)),
        dict(scene="living", text="It means come up to *bed.*", cam=[1.05, 1.2, 0.45, 0.62], p=dict(tv=0.6)),
        dict(scene="black", text="*3:02 AM.*", sfx=["riser"], hold=0.3),
        dict(scene="living", stage="1|Denial", text="You fell asleep on the couch. *Two notes.*", cam=[1.1, 1.25, 0.45, 0.6], sfx=["whistle"], p=dict(tv=0.35)),
        dict(scene="stairs", text="She's just *checking* on you.", cam=[1.05, 1.2, 0.5, 0.4], p=dict(top_light=0)),
        dict(scene="stairs", stage="2|Logic", text="But the whistle is getting *lower.*", cam=[1.15, 1.3, 0.5, 0.3], sfx=["whistle_low"],
             p=dict(figure=[0, 0.9], step=[0, 0.25], eyes=0.4, fh=270)),
        dict(scene="stairs", text="One step at a *time.*", cam=[1.3, 1.5, 0.5, 0.42], sfx=["steps"], p=dict(figure=0.9, step=[0.25, 0.6], eyes=[0.4, 1], fh=270)),
        dict(scene="living", stage="3|Bargaining", text="If you don't move, it can't *see* you. *Right?*", cam=[1.15, 1.3, 0.45, 0.58], p=dict(tv=0.25)),
        dict(scene="living", stage="4|Panic", text="Then it whistles right *behind* the couch.", cam=[1.3, 1.45, 0.5, 0.36], flash=True, fx=["shake"], sfx=["whistle_low", "sting"],
             p=dict(tv=0.25, figure=1, fx=640, fh=900, eyes=[0, 1], grin=[0, 0.4])),
        dict(scene="stairs", stage="5|Acceptance", text="Upstairs, the hall light clicks *on.*", cam=[1.1, 1.3, 0.5, 0.3], sfx=["click"], p=dict(top_light=[0, 1])),
        dict(scene="stairs", text="Mom whispers, don't *answer* it.", cam=[1.3, 1.5, 0.5, 0.25], p=dict(top_light=1, figure=1, fig_kind="adult", step=0, fh=330, eyes=0)),
        dict(scene="face", say="Whistle back, sweetie.", cam=[1.0, 1.25, 0.5, 0.45], fx=["red", "glitch"], sfx=["whistle_low"], p=dict(grin=[0.2, 1], eyes=1)),
        dict(scene="black", text="Only one of them is *Mom.*", sfx=["sting"], hold=0.4),
    ])


COLD = dict(
    slug="17-coldest-ever", fmt="ranks", style="noir", title="Coldest Ever", amb="wind", horror=False, end=4.5,
    series="DAILY RANKS \u00b7 COLDEST EVER", pill_col=(30, 95, 210),
    meter=dict(range=(-100, 0), ticks=[0, -25, -50, -75, -100]),
    ask="COULD YOU LAST 1 MINUTE AT #1?", ask_foot="NEW RANKING EVERY DAY",
    outro="Could you last one minute at number one? Comment yes, or no.",
    choice=(("YES", "hand"), ("NO", "hide")),
    pron={"oymyakon": "ˌYmjəkˈɔn"},
    # facts checked 2026-12-10, sources in captions/16-coldest-ever.txt
    shots=[
        dict(scene="polar", hook="Don't step outside at number 1. It's colder than dry ice.", card="#1 IS COLDER THAN DRY ICE",
             cam=[1.25, 1.4, 0.5, 0.45], fx=["shake"], sfx=["riser"], p=dict(ice=0.3, wind=[0.6, 0.9], frost=[0.2, 0.7], moon=1)),
        dict(scene="polar", text="Your freezer sits at minus *18.* These places make it look *warm.*", cam=[1.0, 1.15, 0.5, 0.5], p=dict(trees=1, aurora=[0.3, 1], wind=0.2)),
        dict(scene="polar", rank=5, label="Snag, Yukon, Canada", stat=-63.0, unit="\u00b0C", sub="FEBRUARY 1947", prev=-18,
             text="*Snag,* Canada. The air was so still, people heard voices *miles* away.", cam=[1.1, 1.3, 0.45, 0.55], p=dict(trees=1, aurora=0.6, wind=0.05, seed=6)),
        dict(scene="polar", rank=4, label="Oymyakon, Russia", stat=-67.7, unit="\u00b0C", sub="FEBRUARY 1933", prev=-63.0,
             text="*Oymyakon,* Russia. About *500* people still live here, all year.", cam=[1.15, 1.35, 0.5, 0.62], p=dict(houses=3, trees=0.5, wind=0.05, seed=8)),
        dict(scene="polar", rank=3, label="Klinck, Greenland", stat=-69.6, unit="\u00b0C", sub="DECEMBER 1991 \u00b7 WMO RECORD", prev=-67.7,
             text="The top of *Greenland's* ice sheet. The coldest ever recorded in the *north.*", cam=[1.1, 1.3, 0.5, 0.5], p=dict(ice=0.9, wind=0.6, aurora=0.4, hue=(100, 200, 255), seed=9)),
        dict(scene="polar", rank=2, label="Vostok Station, Antarctica", stat=-89.2, unit="\u00b0C", sub="JULY 1983", prev=-69.6,
             text="*Vostok* station. The coldest air a thermometer has *ever* measured.", cam=[1.15, 1.4, 0.6, 0.62], p=dict(station=1, aurora=0.7, ice=0.2, wind=0.4, seed=10)),
        dict(scene="polar", rank=1, label="East Antarctic Plateau", stat=-98.0, unit="\u00b0C", sub="SEEN BY SATELLITE", prev=-89.2, flash=True, fx=["shake"], sfx=["chime"],
             text="And number *one.* A high ridge in Antarctica, where satellites saw minus *98.*", cam=[1.2, 1.45, 0.5, 0.5], p=dict(sat=1, ice=0.1, wind=0.9, frost=[0.3, 1], aurora=0.3, hue=(120, 140, 255), seed=12)),
        dict(scene="polar", text="That's *80* degrees colder than your *freezer.*", cam=[1.3, 1.5, 0.5, 0.45], p=dict(ice=0.1, wind=1, frost=1, moon=0.6)),
    ])

# Reel 18 - Sleepover Part 2 (HIDE won P1 3-0; Sleepover P1 = 961 YouTube views). New scene: underbed. New sfx: zip.
SLEEP2 = dict(
    slug="02-sleepover", part=2, style="noir", title="Sleepover", amb="bedroom", end=4.5,
    choice=(("STAY", "hide"), ("RUN", "run")),
    shots=[
        dict(scene="underbed", hook="Don't trust the sleeping bag. The real Jay is under your bed.", card="REAL JAY'S UNDER YOUR BED",
             cam=[1.2, 1.35, 0.42, 0.66], fx=["shake"], sfx=["riser"], p=dict(jay=1, jay_eyes=[0.2, 1], shush=[0, 1], bag_eyes=[0.6, 1.4])),
        dict(scene="underbed", text="You voted *hide.* So you slid under your *bed.*", cam=[1.15, 1.0, 0.5, 0.5], sfx=["creak"], p=dict(bag_eyes=0.5)),
        dict(scene="underbed", text="Then a hand grabbed your *wrist.*", cam=[1.25, 1.45, 0.32, 0.76], flash=True, fx=["shake"], sfx=["sting"], p=dict(hand=[0, 1], bag_eyes=0.3)),
        dict(scene="underbed", text="It's *Jay.* The real one. Finger to his *lips.*", cam=[1.5, 1.7, 0.26, 0.78], p=dict(jay=[0.3, 1], jay_eyes=1, shush=[0, 1], hand=1)),
        dict(scene="phone", tr="whip", text="He *never* sent you that text.", sfx=["ping"],
             p=dict(mode="chat", contact="Jay", stamp="Yesterday 9:02 PM", msgs=[("in", "bro my mom said no"), ("in", "can't come tonight, sorry")])),
        dict(scene="underbed", text="He whispers, it took my *phone.* Then my *sleeping bag.*", cam=[1.45, 1.6, 0.27, 0.76], p=dict(jay=1, jay_eyes=1, shush=0.3, hand=1)),
        dict(scene="underbed", text="Across the room, the bag *unzips.*", cam=[1.45, 1.45, [0.45, 0.66], 0.6], sfx=["zip"], p=dict(unzip=[0, 1], bag_eyes=0)),
        dict(scene="underbed", text="Two bare feet walk to your *bed.*", cam=[1.1, 1.3, 0.62, 0.74], sfx=["steps"], p=dict(unzip=1, feet=[0, 1])),
        dict(scene="underbed", text="Then it *kneels.*", cam=[1.25, 1.25, 0.62, 0.72], hold=0.3, sfx=["creak"], p=dict(unzip=1, feet=1, kneel=[0, 1])),
        dict(scene="underbed", say="Which one of us is Jay?", cam=[1.3, 1.6, 0.66, 0.52], flash=True, fx=["shake", "red"], sfx=["sting"],
             p=dict(unzip=1, feet=1, kneel=1, head=[0, 1], eyes=[0, 1], grin=[0, 0.7])),
        dict(scene="underbed", text="Jay's still holding your wrist. Way too *tight.*", cam=[1.5, 1.75, 0.3, 0.8], fx=["red"], p=dict(jay=1, jay_eyes=1, hand=1, unzip=1, head=1, eyes=0.6, grin=0.5)),
    ])

# Reel 19 - Hottest Ever (ranks, non-horror; follow-up to Coldest Ever, which held 16.2 s avg watch = our best non-Secret-Knock hold).
# New scene: desert (+ reusable heat_haze). Each rank gets 2 shots (reveal, then a closer look) so the picture changes every ~2.5 s.
# Facts checked 2026-12-11, sources in captions/19-hottest-ever.sources.md
HOT = dict(
    slug="19-hottest-ever", fmt="ranks", style="noir", title="Hottest Ever", amb="wind", horror=False, end=4.5,
    series="DAILY RANKS \u00b7 HOTTEST EVER", pill_col=(210, 80, 30), stat_col=(255, 150, 60), meter_col=(255, 90, 40),
    meter=dict(range=(40, 85), ticks=[40, 50, 60, 70, 80]),
    ask="10 STEPS BAREFOOT AT #1?", ask_foot="NEW RANKING EVERY DAY",
    outro="Could you take ten steps barefoot at number one? Comment yes, or no.",
    choice=(("YES", "hand"), ("NO", "hide")),
    pron={"oodnadatta": "ˌudnədˈætə", "mitribah": "mˈɪtɹəbə", "kebili": "kəbˈili", "lut": "lˈut"},
    shots=[
        dict(scene="desert", hook="Don't walk barefoot at number 1. The ground hit 80 degrees.", card="#1: THE GROUND HIT 80\u00b0C",
             cam=[1.25, 1.4, 0.55, 0.5], fx=["shake"], sfx=["riser"], p=dict(dunes=0.9, heat=1, dust=0.5, dusk=0.35, sun_x=600)),
        dict(scene="desert", text="A hot tub is about *40* degrees. Remember that *number.*", cam=[1.0, 1.15, 0.5, 0.55], p=dict(dunes=0.6, heat=0.6, dusk=0.5, mirage=0.8, seed=4)),
        dict(scene="desert", rank=5, label="Oodnadatta, Australia", stat=50.7, unit="\u00b0C", sub="JANUARY 1960", prev=40,
             text="*Oodnadatta,* Australia. In the middle of *summer.*", cam=[1.1, 1.3, 0.45, 0.55], p=dict(rock=1, dunes=0.4, dusk=0.7, heat=0.7, seed=6)),
        dict(scene="desert", text="It's still the hottest ever recorded in *Australia.*", cam=[1.35, 1.5, 0.3, 0.62], p=dict(rock=1, dunes=0.4, dusk=0.75, heat=0.9, dust=0.6, seed=6)),
        dict(scene="desert", rank=4, label="Mitribah, Kuwait", stat=53.9, unit="\u00b0C", sub="JULY 2016", prev=50.7,
             text="*Mitribah,* Kuwait. The hottest ever measured in *Asia.*", cam=[1.15, 1.35, 0.55, 0.6], p=dict(dunes=1, heat=1, dust=0.7, dusk=0.25, seed=8)),
        dict(scene="desert", rank=3, label="Kebili, Tunisia", stat=55.0, unit="\u00b0C", sub="JULY 1931", prev=53.9,
             text="*Kebili,* Tunisia. An oasis town on the edge of the *Sahara.*", cam=[1.1, 1.3, 0.5, 0.58], p=dict(town=4, dunes=0.3, dusk=0.6, heat=0.8, seed=9)),
        dict(scene="desert", text="Africa's record has stood since *1931.*", cam=[1.4, 1.6, 0.7, 0.6], p=dict(town=4, dunes=0.3, dusk=0.65, heat=1, seed=9)),
        dict(scene="desert", rank=2, label="Death Valley, USA", stat=56.7, unit="\u00b0C", sub="JULY 1913 \u00b7 WORLD RECORD", prev=55.0,
             text="*Death Valley,* California. The hottest *air* ever officially *recorded.*", cam=[1.15, 1.4, 0.6, 0.6], p=dict(flat=1, sign=1, dunes=0.2, heat=1, dusk=0.2, mirage=0.8, seed=10)),
        dict(scene="desert", text="That's *134* degrees *Fahrenheit.* In the *shade.*", cam=[1.5, 1.75, 0.72, 0.6], p=dict(flat=1, sign=1, dunes=0.2, heat=1, dusk=0.25, seed=10)),
        dict(scene="desert", rank=1, label="Lut Desert, Iran", stat=80.8, unit="\u00b0C", sub="GROUND \u00b7 SEEN BY SATELLITE", prev=56.7, flash=True, fx=["shake"], sfx=["chime"],
             text="And number *one.* Iran's *Lut* desert. Satellites saw the *ground* hit *80.8.*", cam=[1.2, 1.45, 0.5, 0.5], p=dict(yardang=1, sat=1, dunes=0.3, heat=1, dusk=0.15, seed=12)),
        dict(scene="desert", text="That's *twice* as hot as a hot *tub.*", cam=[1.3, 1.55, 0.5, 0.6], p=dict(yardang=1, dunes=0.3, heat=1, dust=1, dusk=0.4, seed=12)),
    ])

# Reel 20 - Walkie (horror, fresh Part 1 in the winning shape: a sibling's private bedtime ritual copied by something else).
# Family-signal impostor (Secret Knock / Two Honks shape), impossibility visible in frame 1 (brother asleep beside you while
# his walkie talks). New noir scene `walkie`, new `static` sfx, radio voice filter (say=..., radio=True).
WALKIE = dict(
    slug="20-walkie", style="noir", title="Walkie", amb="bedroom", end=4.5,
    choice=(("ANSWER", "radio"), ("SILENT", "sleep")),
    shots=[
        dict(scene="walkie", hook="Don't answer the walkie tonight. Your brother's asleep next to you.", card="HE'S ASLEEP NEXT TO YOU",
             cam=[1.05, 1.18, 0.42, 0.62], fx=["shake"], sfx=["static"], p=dict(rx=1, kid=1)),
        dict(scene="walkie", text="Every night, Max radios you from *his* room.", cam=[1.0, 1.12, 0.55, 0.5], p=dict(rx=[0.6, 0], kid=0, wide=0.3)),
        dict(scene="walkie", text="He always signs off the same way. *Over and out.*", cam=[1.25, 1.4, 0.58, 0.45], sfx=["static"], p=dict(rx=[1, 0])),
        dict(scene="bedroom", text="But tonight he got *scared*, and crawled into *your* bed.", cam=[1.1, 1.25, 0.3, 0.75], p=dict(door_open=0, leak=0.4)),
        dict(scene="black", text="*2:31 AM.*", sfx=["static"], hold=0.4),
        dict(scene="walkie", text="The walkie *clicks* on.", cam=[1.4, 1.6, 0.58, 0.45], fx=["shake"], p=dict(rx=1, kid=1, wide=0.2)),
        dict(scene="walkie", say="Come to my room. Over.", radio=True, cam=[1.6, 1.8, 0.6, 0.4], sfx=["static"], p=dict(rx=1)),
        dict(scene="walkie", text="That's *his* voice. Max is right here. *Asleep.*", cam=[1.15, 1.3, 0.3, 0.72], p=dict(rx=0.4, kid=1)),
        dict(scene="hall", text="Across the hall, his door is *open.*", cam=[1.0, 1.15, 0.5, 0.5], sfx=["creak"], p=dict(end_open=[0.1, 0.5], lamp=0.4, light=(120, 200, 140))),
        dict(scene="hall", text="Something in his doorway is holding *his* walkie.", cam=[1.25, 1.5, 0.5, 0.52], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(end_open=0.5, lamp=0.35, light=(120, 200, 140), figure=[0, 1], dist=0.15, eyes=[0, 1])),
        dict(scene="walkie", say="I can hear you breathing. Over.", radio=True, cam=[1.5, 1.75, 0.56, 0.42], fx=["red"], sfx=["static"], p=dict(rx=1, hand=[0, 0.6])),
        dict(scene="walkie", text="Then Max opens his eyes, and whispers, *don't press it.*", cam=[1.2, 1.45, 0.3, 0.72], fx=["red"], p=dict(rx=0.5, kid=1, kid_eyes=[0, 1], hand=0.6), hold=0.3),
    ])

# Reel 21 - Meteor Showers ranked (ranks, non-horror; early seasonal trend: Geminids peak Sun night Dec 13-14, 2026).
# New noir scene `sky` (Milky Way, meteors streaming from a radiant with eased trails, comet, asteroid, stargazers with a red headlamp,
# shot-clock fireball) + `night` ambience + `streak` sfx. Facts checked 2026-12-11 (IMO calendar), sources in captions/21-meteor-showers.sources.md
SKY = dict(
    slug="21-meteor-showers", fmt="ranks", style="noir", title="Meteor Showers", amb="night", horror=False, end=4.5,
    series="DAILY RANKS \u00b7 METEOR SHOWERS", pill_col=(60, 70, 170), stat_col=(200, 225, 255), meter_col=(170, 150, 255),
    meter=dict(range=(0, 160), ticks=[0, 50, 100, 150]),
    ask="EVER SEEN A SHOOTING STAR?", ask_foot="#1 PEAKS SUNDAY NIGHT",
    outro="Have you ever seen a shooting star? Comment yes, or no.",
    choice=(("YES", "eye"), ("NO", "sleep")),
    pron={"aquariids": "\u0259kw\u02c8\u025b\u0279i\u026adz", "orionids": "\u0254\u0279\u02c8a\u026a\u0259n\u026adz", "quadrantids": "kw\u0251d\u0279\u02c8\u00e6nt\u026adz",
          "perseids": "p\u02c8\u025c\u0279si\u026adz", "geminids": "\u02a4\u02c8\u025bm\u026an\u026adz", "eta": "\u02c8e\u026at\u0259"},
    shots=[
        dict(scene="sky", hook="Look up Sunday night. Number 1 drops 150 shooting stars an hour.", card="#1 PEAKS THIS SUNDAY",
             cam=[1.05, 1.2, 0.5, [0.55, 0.45]], fx=["shake"], sfx=["riser", "streak"], p=dict(rate=[0.5, 1.0], rx=600, ry=260, people=1, lamp=1, snow=0.7, trees=1, milky=0.7, radiant=0.6, seed=3)),
        dict(scene="sky", text="Meteor showers, ranked by shooting stars per *hour.*", cam=[1.25, 1.05, [0.35, 0.6], 0.4], sfx=["streak"],
             p=dict(rate=0.25, rx=500, ry=200, milky=1, trees=1, snow=0.3, seed=4)),
        dict(scene="sky", rank=5, label="Orionids", stat=20, unit="/HR", sub="OCTOBER \u00b7 HALLEY'S COMET", prev=0,
             text="*Orionids.* About *20* an hour, every *October.*", cam=[1.1, 1.25, 0.55, 0.45], sfx=["streak"], p=dict(rate=0.12, rx=650, ry=330, warm=0.3, milky=0.5, trees=0.6, seed=5)),
        dict(scene="sky", text="Crumbs from *Halley's* comet, at *67* kilometers a *second.*", cam=[1.15, 1.45, [0.4, 0.55], 0.3], sfx=["streak"],
             p=dict(comet=1, rate=0.15, rx=650, ry=330, warm=0.3, milky=0.4, seed=5)),
        dict(scene="sky", rank=4, label="Eta Aquariids", stat=50, unit="/HR", sub="MAY \u00b7 HALLEY'S COMET AGAIN", prev=20,
             text="*Eta Aquariids.* Up to *50* an hour, every *May.*", cam=[1.1, 1.3, 0.5, 0.5], sfx=["streak"], p=dict(rate=0.3, rx=300, ry=560, warm=0.5, milky=0.9, seed=6)),
        dict(scene="sky", text="Same comet. *Halley* hits us *twice* a year.", cam=[1.5, 1.25, 0.45, 0.28], p=dict(comet=[0.4, 1], rate=0.1, rx=300, ry=560, warm=0.5, milky=0.6, seed=6)),
        dict(scene="sky", rank=3, label="Quadrantids", stat=80, unit="/HR", sub="JANUARY \u00b7 PEAK LASTS HOURS", prev=50,
             text="*Quadrantids.* Up to *80,* but only for a few *hours.*", cam=[1.1, 1.3, 0.6, 0.55], sfx=["streak"], p=dict(rate=0.5, rx=450, ry=150, snow=1, trees=1, milky=0.4, seed=7)),
        dict(scene="sky", rank=2, label="Perseids", stat=100, unit="/HR", sub="AUGUST \u00b7 COMET SWIFT-TUTTLE", prev=80,
             text="*Perseids.* About *100,* on warm *August* nights.", cam=[1.1, 1.3, 0.45, 0.5], sfx=["streak"], p=dict(rate=0.6, rx=720, ry=240, col=(255, 240, 205), warm=1, milky=1, people=1, seed=8)),
        dict(scene="sky", text="The most *famous* one. But not the *best.*", cam=[1.45, 1.7, 0.4, 0.68], p=dict(rate=0.45, rx=720, ry=240, col=(255, 240, 205), warm=1, milky=1, people=1, seed=8)),
        dict(scene="sky", rank=1, label="Geminids", stat=150, unit="/HR", sub="DEC 13-14 \u00b7 ASTEROID PHAETHON", prev=100, flash=True, fx=["shake"], sfx=["chime", "streak"],
             text="Number *one.* The *Geminids.* Up to *150* an hour.", cam=[1.15, 1.35, 0.55, 0.42], p=dict(rate=1.0, rx=600, ry=260, snow=0.7, trees=1, milky=0.7, radiant=1, fireball=1.2, seed=3)),
        dict(scene="sky", text="And they come from an *asteroid,* not a *comet.*", cam=[1.2, 1.45, 0.5, 0.3], sfx=["streak"], p=dict(asteroid=1, rate=0.2, rx=600, ry=260, milky=0.3, seed=9)),
        dict(scene="sky", text="They peak *this Sunday* night. The moon sets *early.*", cam=[1.0, 1.2, [0.55, 0.7], 0.6], sfx=["streak"], p=dict(rate=0.7, rx=600, ry=260, moon=1, snow=0.7, trees=1, people=1, lamp=1, milky=0.6, seed=3)),
        dict(scene="sky", text="Go somewhere *dark* after *ten.* Give your eyes *20* minutes.", cam=[1.35, 1.6, 0.36, 0.7], sfx=["streak"], p=dict(rate=0.9, rx=600, ry=260, snow=0.7, trees=1, people=1, lamp=[1, 0], milky=0.8, radiant=0.5, seed=3)),
    ])

# Reel 22 - Lullaby (horror, fresh Part 1 in the winning shape: Mom's private bedtime ritual - two sung lines, you sing the third -
# copied by something standing behind her on the video call). Impossibility visible in frame 1 (a figure in the dark doorway behind
# Mom, mouthing her song). New noir scene `videocall`, new `lullaby` sfx (original music-box phrase), vote icon `phone`.
LULLABY = dict(
    slug="22-lullaby", style="noir", title="Lullaby", amb="bedroom", end=4.5,
    choice=(("HANG UP", "phone"), ("TELL HER", "eye")),
    shots=[
        dict(scene="videocall", hook="Don't sing back tonight. Something behind Mom knows the words.", card="SOMETHING BEHIND MOM",
             cam=[1.25, 1.45, 0.42, 0.36], fx=["shake"], sfx=["lullaby"], p=dict(sing=1, fig=1, mouth=1, door=1, notes=0.6, clock=64)),
        dict(scene="videocall", text="When Mom travels for work, she video calls you at *nine.*", cam=[1.0, 1.12, 0.5, 0.48], p=dict(sing=0.3, fig=0, door=0.25, clock=12)),
        dict(scene="videocall", text="She sings the *same two lines* of your lullaby.", cam=[1.35, 1.6, 0.53, 0.4], sfx=["lullaby"], p=dict(sing=1, fig=0, door=0.25, notes=1, clock=30)),
        dict(scene="bedroom", text="And you sing the *third* line back. *Only* you two know it.", cam=[1.1, 1.25, 0.3, 0.75], p=dict(door_open=0, leak=0.3)),
        dict(scene="black", text="*Tonight,* she's in a hotel, *four hundred* miles away.", hold=0.3),
        dict(scene="videocall", text="She starts to sing. Behind her, the bathroom door is *open.*", cam=[1.15, 1.35, [0.48, 0.38], 0.4], sfx=["lullaby"], p=dict(sing=1, door=[0.3, 1], notes=0.6, clock=41)),
        dict(scene="videocall", text="Something in the dark is mouthing the words *with* her.", cam=[1.5, 1.9, 0.3, 0.3], fx=["shake"], sfx=["sting"], p=dict(sing=1, door=1, fig=[0, 1], mouth=1, clock=47)),
        dict(scene="videocall", text="Mom can't see it. *Her camera can.*", cam=[1.2, 1.4, 0.45, 0.4], p=dict(sing=1, door=1, fig=1, mouth=1, clock=53)),
        dict(scene="videocall", text="She stops after line *two,* and waits for *you.*", cam=[1.4, 1.65, 0.55, 0.42], p=dict(sing=0, door=1, fig=1, mouth=0, clock=58)),
        dict(scene="videocall", say="And I'll be home by morning.", radio=True, cam=[1.6, 2.0, 0.36, 0.3], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(sing=0, door=1, fig=1, mouth=1, lean=[0, 0.8], feyes=[0, 1], clock=61)),
        dict(scene="videocall", text="*Your* line. In *your* voice.", cam=[1.3, 1.55, 0.45, 0.35], fx=["red"], p=dict(sing=0, door=1, fig=1, lean=0.8, feyes=1, clock=64)),
        dict(scene="videocall", text="And Mom just *smiles.* She thinks *you* sang it.", cam=[1.15, 1.35, 0.5, 0.42], fx=["red"], p=dict(sing=0.2, door=1, fig=1, lean=0.8, feyes=1, mouth=0.4, freeze=1, clock=68), hold=0.3),
    ])

# Reel 23 - Most searched games of 2026 (non-horror, ranks; early trend: Google Year in Search 2026 published Dec 9, "Wrapped"
# season). New noir scene `gamer` (over-the-shoulder gaming setup lit by the monitor, live-typing search bar + climbing trend
# chart, RGB, steam, gold confetti burst for #1), `keys` sfx, `room` ambience, vote icons `check` / `cross`.
# Facts: Google Year in Search 2026, Games (global), data Jan 1 - Nov 23 2026. Sources in captions/23-most-searched-games.sources.md
GAMES = dict(
    slug="23-most-searched-games", fmt="ranks", style="noir", title="Most Searched Games", amb="room", horror=False, end=4.5,
    series="DAILY RANKS · 2026 WRAPPED", pill_col=(150, 40, 120),
    ask="DID YOU GUESS #1?", ask_foot="FULL TOP 10 IN THE CAPTION",
    outro="Did you guess number one? Comment yes, or no.",
    choice=(("YES", "check"), ("NO", "cross")),
    pron={"pokopia": "pˌOkˈOpiə", "forza": "fˈɔɹzə", "requiem": "ɹˈɛkwiəm", "ocarina": "ˌɑkəɹˈinə", "zelda": "zˈɛldə", "pokemon": "pˈOkimˌɑn"},
    shots=[
        dict(scene="gamer", hook="Google just ranked the most searched games of this year. Guess number 1.", card="GUESS #1 BEFORE THE END",
             cam=[1.0, 1.18, 0.5, 0.52], sfx=["keys", "riser"], p=dict(q="most searched games 2026", chart=[0, 1], hue=[110, 170, 255], kid=1, lean=[0, 0.6])),
        dict(scene="gamer", text="Ranked by Google searches, *January* to *November.*", cam=[1.3, 1.5, 0.5, 0.45], p=dict(q="most searched games 2026", typed=1, chart=1, hue=[110, 170, 255], kid=0.6)),
        dict(scene="gamer", rank=5, label="Resident Evil Requiem", sub="THE ONLY HORROR GAME IN THE TOP 5", sfx=["keys"],
             text="Number *five.* Resident Evil *Requiem.*", cam=[1.1, 1.25, 0.5, 0.55], p=dict(q="resident evil requiem", chart=[0, 0.5], hue=[230, 50, 50], kid=1)),
        dict(scene="gamer", text="The *only* horror game in the top *five.*", cam=[1.55, 1.75, 0.5, 0.48], p=dict(q="resident evil requiem", typed=1, chart=[0.5, 0.8], hue=[230, 50, 50], kid=0.3, leds=0.3)),
        dict(scene="gamer", rank=4, label="Zelda: Ocarina of Time", sub="FIRST RELEASED IN 1998", sfx=["keys"],
             text="Number *four.* Zelda, *Ocarina of Time.*", cam=[1.1, 1.3, 0.45, 0.55], p=dict(q="zelda ocarina of time", chart=[0, 0.6], hue=[70, 220, 130], kid=1)),
        dict(scene="gamer", text="A game from *1998,* searched like it's *brand new.*", cam=[1.45, 1.25, 0.55, 0.5], p=dict(q="zelda ocarina of time", typed=1, chart=[0.6, 1], hue=[70, 220, 130], kid=0.8, mug=1)),
        dict(scene="gamer", rank=3, label="Forza Horizon 6", sub="RACING · SET IN JAPAN", sfx=["keys"],
             text="Number *three.* Forza Horizon *6.*", cam=[1.1, 1.3, 0.55, 0.55], p=dict(q="forza horizon 6", chart=[0, 0.8], hue=[255, 150, 40], kid=1, leds=1)),
        dict(scene="gamer", rank=2, label="Pokémon Pokopia", sub="A COZY POKÉMON LIFE SIM", sfx=["keys"],
             text="Number *two.* Pokemon *Pokopia.* A cozy *life sim.*", cam=[1.1, 1.3, 0.45, 0.52], p=dict(q="pokemon pokopia", chart=[0, 0.9], hue=[255, 200, 60], kid=1)),
        dict(scene="gamer", text="It beat almost *every* game on Earth. Except *one.*", cam=[1.6, 1.9, 0.5, 0.5], fx=["shake"], sfx=["riser"],
             p=dict(q="most searched game 2026", typed=1, chart=1, hue=[200, 210, 230], kid=0.5, lean=[0.3, 1])),
        dict(scene="gamer", rank=1, label="Grand Theft Auto VI", sub="MOST SEARCHED GAME OF 2026", flash=True, fx=["shake"], sfx=["chime", "keys"],
             text="Number *one.* Grand Theft Auto *Six.*", cam=[1.15, 1.35, 0.5, 0.5], p=dict(q="gta 6", chart=[0, 1], hue=[255, 70, 190], kid=1, burst=1, leds=1)),
        dict(scene="gamer", text="The most searched game on the *planet* this year.", cam=[1.0, 1.2, [0.5, 0.5], 0.55], p=dict(q="gta 6", typed=1, chart=1, hue=[255, 70, 190], kid=1, burst=0.6, leds=1, lean=[0, 0.5])),
        dict(scene="gamer", text="Numbers *six* to *ten* are in the *caption.*", cam=[1.35, 1.15, 0.5, 0.45], p=dict(q="top 10 games 2026", chart=1, hue=[110, 170, 255], kid=0.7)),
    ])

# Reel 24 - Sleigh Bell (horror, fresh Part 1 in the winning shape, seasonal: Dad's private Christmas Eve ritual - one ring of a
# sleigh bell on the roof means "Santa's here, go to sleep" - copied by something on the roof while Dad sleeps on the couch).
# Impossibility visible in frame 1 (a long thin thing crouched on the skylight holding the bell). New noir scene `roof` (attic
# skylight over your bed, frost, footprints in roof snow), new modal-synthesis `bell` sfx, effects bus with room reverb, vote icon `bell`.
BELL = dict(
    slug="24-sleigh-bell", style="noir", title="Sleigh Bell", amb="bedroom", end=4.5, pron={"santa's": "sˈæntəz"},
    choice=(("PRETEND", "sleep"), ("WAKE DAD", "bell")),
    shots=[
        dict(scene="roof", hook="Don't look up. Dad's bell is ringing, but he's asleep.", card="DAD'S ASLEEP DOWNSTAIRS",
             cam=[1.2, 1.35, 0.5, 0.42], fx=["shake"], sfx=["bell"], p=dict(fig=1, feyes=1, bell=1, ring=1, prints=1, lean=0.3)),
        dict(scene="bedroom", text="Every Christmas Eve, Dad climbs onto the roof and rings *one* sleigh bell.", cam=[1.0, 1.12, 0.4, 0.6], p=dict(door_open=0, leak=0.3)),
        dict(scene="roof", text="One ring means, *Santa's here. Go to sleep.*", cam=[1.05, 1.2, 0.5, 0.45], sfx=["bell"], p=dict(fig=0, prints=0)),
        dict(scene="bedroom", text="You're twelve now. You *know* it's him. You never tell him.", cam=[1.15, 1.3, 0.3, 0.72], p=dict(door_open=0, leak=0.3)),
        dict(scene="black", text="This year, Dad hurt his back. *No ladder. No bell.*", hold=0.3),
        dict(scene="living", text="He fell asleep on the couch at ten, under the tree.", cam=[1.0, 1.15, 0.45, 0.6], p=dict(tv=0.25, tv_col=(90, 110, 170), tree=1)),
        dict(scene="black", text="*Eleven fifty eight.*", hold=0.4),
        dict(scene="roof", text="The bell rings. *Once.* Right above your bed.", cam=[1.3, 1.5, 0.5, 0.45], fx=["shake"], sfx=["bell"], p=dict(fig=0, prints=0)),
        dict(scene="roof", text="Bare footprints in the snow, from the chimney to *your* window.", cam=[1.2, 1.45, [0.38, 0.48], [0.4, 0.55]], sfx=["creak"], p=dict(fig=0, prints=[0, 1])),
        dict(scene="roof", text="Something long and thin is crouched on the glass, holding *Dad's* bell.", cam=[1.25, 1.55, 0.5, 0.45], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(fig=[0, 1], feyes=[0, 1], bell=1, ring=0.4, prints=1, lean=[0, 0.4])),
        dict(scene="roof", say="Santa's here. Go to sleep.", radio=True, cam=[1.5, 1.8, 0.52, 0.48], fx=["red"], sfx=["bell"], p=dict(fig=1, feyes=1, bell=1, ring=1, prints=1, lean=[0.4, 0.8])),
        dict(scene="roof", text="*Dad's* words. *Dad's* voice. And it puts one hand on the glass.", cam=[1.35, 1.6, 0.45, 0.5], fx=["red"], p=dict(fig=1, feyes=1, bell=1, prints=1, lean=0.8, hand=[0, 1])),
        dict(scene="roof", text="Then it rings the bell *twice.* Dad never rings it *twice.*", cam=[1.2, 1.4, 0.5, 0.46], fx=["red"], sfx=["bell"], p=dict(fig=1, feyes=1, bell=1, ring=1, prints=1, lean=0.8, hand=1), hold=0.3),
    ])

# Reel 25 - Candle (horror, fresh Part 1, winning shape: Dad's private power-cut ritual - one candle in the hall window and his line
# "stay where I can see you, kiddo" - copied by something in the house while Dad is visible outside shovelling in a winter storm).
# Research rules: ~105 words, end=3.0, "..." before the reveal, last shot returns to the hook location (hall) so it loops.
# New noir scene `candle` (dark upstairs hall lit by one candle, storm + Dad's flashlight seen through the end window; yard view),
# `storm` ambience (wind gusts + window-gap whistle + snow thumps, no house hum: the power is out), `match` sfx, vote icon `candle`.
CANDLE = dict(
    slug="25-candle", style="noir", title="Candle", amb="storm", end=3.0,
    choice=(("BLOW IT OUT", "candle"), ("CALL DAD", "hand")),
    shots=[
        dict(scene="candle", hook="Don't follow the candle. Dad's outside, but it's moving.", card="DAD'S OUTSIDE",
             cam=[1.35, 1.5, 0.45, 0.44], fx=["shake"], sfx=["creak"], p=dict(view="hall", lit=1, fig=1, feyes=1, carry=[0.12, 0.2], dad=1)),
        dict(scene="candle", text="When the power goes out, Dad lights *one* candle in the hall window.", cam=[1.0, 1.15, 0.5, 0.5], sfx=["match"], p=dict(view="hall", lit=[0.3, 1], dad=0)),
        dict(scene="candle", text="And he always says, *stay where I can see you, kiddo.*", cam=[1.3, 1.5, 0.5, 0.52], p=dict(view="hall", lit=1, dad=0)),
        dict(scene="black", text="Tonight the storm takes the power at *two.*", hold=0.3),
        dict(scene="candle", text="Dad's already outside, digging out the car.", cam=[1.0, 1.15, 0.5, 0.5], sfx=["steps_snow"], p=dict(view="yard", dad=1, lit=0)),
        dict(scene="candle", text="You can see his flashlight from your window.", cam=[1.5, 1.7, 0.6, 0.55], p=dict(view="yard", dad=1, lit=0)),
        dict(scene="candle", text="Then... the candle in the hall lights. *By itself.*", cam=[1.2, 1.4, 0.5, 0.5], sfx=["match"], p=dict(view="hall", lit=[0, 1], dad=1)),
        dict(scene="candle", text="Dad's flashlight is still out by the car.", cam=[1.6, 1.8, 0.6, 0.55], p=dict(view="yard", dad=1, lit=1)),
        dict(scene="candle", text="And the candle starts down the hall... carried by something *way* too tall.", cam=[1.25, 1.45, 0.45, 0.45], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(view="hall", lit=1, fig=[0, 1], feyes=[0, 1], carry=[0, 0.3], dad=1)),
        dict(scene="candle", say="Stay where I can see you, kiddo.", cam=[1.4, 1.6, 0.45, 0.35], fx=["red"], sfx=["steps_slow"], p=dict(view="hall", lit=1, fig=1, feyes=1, carry=[0.3, 0.55], dad=1)),
        dict(scene="candle", text="*Dad's* words. *Dad's* voice.", cam=[1.3, 1.45, 0.45, 0.35], fx=["red"], p=dict(view="hall", lit=1, fig=1, feyes=1, carry=[0.55, 0.65], dad=1)),
        dict(scene="candle", text="Outside, Dad's light swings up at your window. He's waving his arms. *No.*", cam=[1.3, 1.5, 0.6, 0.5], p=dict(view="yard", dad=1, lit=1, look=[0, 1])),
        dict(scene="candle", text="The candle is at your door now.", cam=[1.1, 1.3, 0.45, 0.4], fx=["red"], sfx=["creak"], p=dict(view="hall", lit=1, fig=1, feyes=1, carry=[0.7, 1], blown=[0, 0.4], dad=1), hold=0.3),
    ])

# Reel 26 - Thin Ice (horror, fresh Part 1, winning shape: Dad's private winter ritual - he walks out on the frozen pond first and
# stomps twice = "safe, you can skate" - copied by something UNDER the ice while Dad stands right next to you on the bank).
# New location (frozen pond at night), new monster (pressed under the ice, wearing the scarf Dad lost out there last winter).
# Research rules: ~105 words, end=3.0, "..." before the reveal, one-word beats on the peak, last shot back on the bank (loop).
# New noir scene `pond` (cached static layers), sfx `ice_thump` / `ice_crack` (dispersive ice "pew"), ambience `ice`, vote icons run/hand.
ICE = dict(
    slug="26-thin-ice", style="noir", title="Thin Ice", amb="ice", end=3.0,
    choice=(("RUN", "run"), ("DON'T MOVE", "hand")),
    shots=[
        dict(scene="pond", hook="Don't step on the ice. Dad's stomp came from under it.", card="IT CAME FROM UNDER",
             cam=[1.4, 1.55, 0.5, 0.55], fx=["shake"], sfx=["ice_thump"], p=dict(view="bank", dad=1, under=1, near=0.62, crack=[0.1, 0.3], feyes=1.0, beam=1, thumps=(0.32, 0.87))),
        dict(scene="pond", text="Every winter, Dad walks out on the pond first.", cam=[1.0, 1.15, 0.5, 0.45], sfx=["steps_snow"], p=dict(view="bank", dadice=1)),
        dict(scene="pond", text="*Two* stomps means the ice is safe.", cam=[1.3, 1.45, 0.52, 0.5], sfx=["ice_thump"], p=dict(view="bank", dadice=1, thumps=(0.32, 0.87))),
        dict(scene="pond", text="Tonight he's still on the bank, lacing his boots. Right next to you.", cam=[1.05, 1.2, 0.35, 0.55], sfx=["cloth"], p=dict(view="bank", dad=1)),
        dict(scene="pond", text="Then... *two stomps.* From the middle of the pond.", cam=[1.25, 1.45, 0.5, 0.48], sfx=["ice_thump"], p=dict(view="bank", dad=1, thumps=(0.32, 0.87))),
        dict(scene="pond", text="Dad's flashlight finds a shape *under* the ice.", cam=[1.2, 1.4, 0.48, 0.48], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(view="bank", dad=1, beam=[0, 1], under=[0, 1], near=0.25, feyes=0)),
        dict(scene="pond", text="It's wearing the red scarf Dad lost out here *last winter.*", cam=[1.6, 1.85, 0.52, 0.47], p=dict(view="bank", dad=1, beam=1, under=1, near=0.25, feyes=[0, 1])),
        dict(scene="pond", text="It stomps again. *Closer.*", cam=[1.3, 1.5, 0.5, 0.55], fx=["shake"], sfx=["ice_thump"], p=dict(view="bank", dad=1, beam=1, under=1, near=[0.25, 0.55], feyes=1, crack=[0, 0.4], thumps=(0.32, 0.87))),
        dict(scene="pond", say="It's safe, bud. Come on out.", cam=[1.5, 1.7, 0.5, 0.6], fx=["red"], p=dict(view="bank", dad=1, beam=1, under=1, near=0.6, feyes=1, crack=0.4)),
        dict(scene="pond", text="*Dad's* voice. And Dad hasn't said a word.", cam=[1.2, 1.35, 0.35, 0.5], fx=["red"], p=dict(view="bank", dad=1, beam=1, under=1, near=0.6, feyes=1, crack=0.4)),
        dict(scene="pond", text="That's when you look down. Your skates are already *on the ice.*", cam=[1.0, 1.15, 0.5, 0.5], sfx=["ice_crack"], p=dict(view="down", hand=[0, 1], crack=[0, 0.6])),
        dict(scene="pond", text="Dad grabs your arm. *Don't. Move.*", cam=[1.35, 1.55, 0.45, 0.58], fx=["red"], sfx=["ice_thump1"],
             p=dict(view="bank", dad=1, beam=1, under=1, near=0.75, feyes=1, crack=[0.4, 0.7], skates=1, thumps=(0.32,)), hold=0.3),
    ])

# Reel 27 - Lullaby Part 2 (Lullaby P1 hit 310 IG views = 2x+ the median of our last 10 -> Part 2 as the next Reel; vote TELL HER won).
# Twist: Mom turns, her doorway is empty - because the thing has left her call and is now standing in YOUR bedroom door, seen only
# in your own little self-view box. New: noir `_self_view` (your face + your door + the thing, psz grows the box), plean/pmouth.
# Research rules: ~105 words, end=3.0, "..." before the reveal, one-word beats, last shot = hook framing (loop).
LULL2 = dict(
    slug="27-lullaby", part=2, style="noir", title="Lullaby", amb="bedroom", end=3.0,
    choice=(("SING", "phone"), ("TURN AROUND", "eye")),
    shots=[
        dict(scene="videocall", hook="Don't sing your line. It's behind you now, not Mom.", card="IT'S BEHIND YOU NOW",
             cam=[1.45, 1.6, 0.6, 0.36], fx=["shake"], sfx=["sting"], p=dict(sing=0, door=1, fig=0, psz=2.3, pdoor=1, pfig=1, peyes=1, plean=0.15, clock=95)),
        dict(scene="videocall", text="You voted *tell her.* So you whisper... Mom. Something's *behind* you.", cam=[1.25, 1.4, 0.4, 0.38], p=dict(sing=0, door=1, fig=1, lean=0.8, feyes=1, clock=70)),
        dict(scene="videocall", text="She turns around. The bathroom door is wide open. *Empty.*", cam=[1.1, 1.3, 0.35, 0.4], sfx=["creak"], p=dict(sing=0, door=1, fig=0, mturn=[0, 1], clock=76)),
        dict(scene="videocall", say="There's nothing here, sweetie. Sing me your line.", radio=True, cam=[1.35, 1.55, 0.5, 0.42], p=dict(sing=0.6, door=1, fig=0, clock=81)),
        dict(scene="videocall", text="Then you see the little box in the corner. *Your* camera.", cam=[1.05, 1.75, 0.68, 0.34], hold=0.3, p=dict(sing=0.3, door=1, fig=0, psz=1.15, pdoor=0, clock=84)),
        dict(scene="videocall", text="Your bedroom door is behind you. You *closed* it.", cam=[1.6, 1.9, 0.66, 0.36], sfx=["door_open"], p=dict(sing=0, door=1, fig=0, psz=1.6, pdoor=[0, 1], clock=86)),
        dict(scene="videocall", text="It's open now... and something *pale* is standing in it.", cam=[1.7, 2.0, 0.64, 0.36], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(sing=0, door=1, fig=0, psz=1.6, pdoor=1, pfig=[0, 1], peyes=[0, 1], clock=89)),
        dict(scene="videocall", text="It left Mom's call. It's in *your* room.", cam=[1.3, 1.5, 0.6, 0.38], fx=["red"], p=dict(sing=0, door=1, fig=0, psz=2.0, pdoor=1, pfig=1, peyes=1, clock=91)),
        dict(scene="videocall", text="It bends down... right beside your *ear.*", cam=[1.55, 1.8, 0.6, 0.4], fx=["red"], sfx=["cloth"], p=dict(sing=0, door=1, fig=0, psz=2.0, pdoor=1, pfig=1, peyes=1, plean=[0.15, 1], clock=93)),
        dict(scene="videocall", say="Go on, baby. Sing it.", radio=True, cam=[1.2, 1.4, 0.4, 0.42], p=dict(sing=0.4, door=1, fig=0, psz=1.4, pdoor=1, pfig=1, peyes=1, plean=1, clock=96)),
        dict(scene="videocall", text="Its mouth is already open. *Waiting* for your line.", cam=[1.6, 1.85, 0.6, 0.4], fx=["red"], p=dict(sing=0, door=1, fig=0, psz=2.0, pdoor=1, pfig=1, peyes=1, plean=1, pmouth=[0, 1], clock=99)),
        dict(scene="videocall", text="Sing, and it sings *with* you. Turn around, and you'll see it.", cam=[1.45, 1.6, 0.6, 0.36], fx=["red"], p=dict(sing=0, door=1, fig=0, psz=2.3, pdoor=1, pfig=1, peyes=1, plean=1, pmouth=1, clock=102), hold=0.3),
    ])

# Reel 28 - Monthly Photo (horror, fresh Part 1, winning shape: Dad's private ritual - one photo of you at the end of the driveway on
# the 1st of every month, in a shared album - and a pale thing one step closer in every photo; Dad has been away all December, yet
# tonight a new photo uploads from his phone: you asleep, the thing reflected in your window holding his phone).
# Format copied (formula only): the year-end "camera roll / month by month" scroll, told as a story = a built-in visual change per beat.
# New noir scene `photos` (phone album grid + cached flash photos with date stamps), sfx `shutter`. Research rules: ~105 words,
# end=3.0, "..." before the reveal, last shot back on tonight's photo (loop).
PHOTO = dict(
    slug="28-monthly-photo", style="noir", title="Monthly Photo", amb="bedroom", end=3.0,
    choice=(("DELETE IT", "cross"), ("CALL DAD", "phone")),
    shots=[
        dict(scene="photos", hook="Don't open Dad's new photo. He's been away all month.", card="DAD'S AWAY ALL MONTH",
             cam=[1.55, 1.7, 0.62, 0.4], fx=["shake"], sfx=["ping"], p=dict(view="photo", kind="room")),
        dict(scene="photos", text="On the first of every month, Dad takes one photo of you at the end of the driveway.", cam=[1.0, 1.15, 0.5, 0.42], sfx=["shutter"], p=dict(view="grid", sel=-1)),
        dict(scene="photos", text="Same spot. Same smile. Every month.", cam=[1.2, 1.35, 0.5, 0.55], sfx=["shutter"], p=dict(view="photo", kind="drive", m=2)),
        dict(scene="photos", text="Tonight you scroll back through all of them.", cam=[1.1, 1.25, 0.5, 0.45], sfx=["cloth"], p=dict(view="grid", sel=[0, 10])),
        dict(scene="photos", text="January... something pale, at the edge of the trees.", cam=[1.5, 1.9, [0.5, 0.62], [0.47, 0.5]], p=dict(view="photo", kind="drive", m=1)),
        dict(scene="photos", text="April. It's out of the trees.", cam=[1.4, 1.6, 0.56, 0.4], sfx=["tick"], p=dict(view="photo", kind="drive", m=4)),
        dict(scene="photos", text="August. Halfway up the driveway.", cam=[1.3, 1.5, 0.55, 0.42], sfx=["tick"], p=dict(view="photo", kind="drive", m=8)),
        dict(scene="photos", text="November... its hand is on your *shoulder.*", cam=[1.3, 1.6, 0.55, 0.45], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(view="photo", kind="drive", m=11, hand=1)),
        dict(scene="photos", text="Dad's been away since the first. There *is* no December photo.", cam=[1.2, 1.4, 0.5, 0.62], p=dict(view="grid", sel=11)),
        dict(scene="photos", text="Then one uploads. From *Dad's* phone.", cam=[1.3, 1.5, 0.62, 0.6], sfx=["ping"], p=dict(view="grid", sel=11, new=[0, 1])),
        dict(scene="photos", text="It's you... asleep. In this bed. *Two minutes ago.*", cam=[1.1, 1.3, 0.4, 0.5], fx=["red"], p=dict(view="photo", kind="room")),
        dict(scene="photos", text="And in your window, something is holding Dad's phone.", cam=[1.5, 1.85, 0.63, 0.41], fx=["red"], p=dict(view="photo", kind="room")),
        dict(scene="photos", say="Smile, kiddo.", radio=True, cam=[1.6, 1.9, 0.63, 0.41], fx=["red"], p=dict(view="photo", kind="room")),
        dict(scene="photos", text="Then the flash goes off. *Behind you.*", cam=[1.5, 1.65, 0.62, 0.4], fx=["red", "shake"], sfx=["shutter"], p=dict(view="photo", kind="room", flashk=[0, 0.3]), hold=0.3),
    ])

# Reel 29 - Sleigh Bell Part 2 (PRETEND won 2-0; Sleigh Bell P1 had the best average hold we've had, 20-31 s). Christmas Eve ritual
# continues: you pretend to sleep, the skylight opens, the thing comes INTO the attic room, says Dad's line over your bed; then the real
# Dad calls up from the couch downstairs (he heard the bell too), and it sets Dad's bell on your pillow and rings it once by your ear.
# New roof params: open (skylight swings open, snow falls into the room), inside (it's in the room, bent over your bed), pbell (bell
# on your pillow). Research rules: ~105 words, end=3.0, "..." before the reveal, last shot = hook framing (loop), amb_map.
BELL2 = dict(
    slug="24-sleigh-bell", part=2, style="noir", title="Sleigh Bell", amb="bedroom", amb_map=True, end=3.0, pron={"santa's": "sˈæntəz"},
    choice=(("OPEN YOUR EYES", "eye"), ("STAY STILL", "sleep")),
    shots=[
        dict(scene="roof", hook="Don't open your eyes. Dad's bell is on your pillow.", card="IT'S IN YOUR ROOM",
             cam=[1.35, 1.5, 0.5, 0.62], fx=["shake"], sfx=["bell"], p=dict(open=1, inside=1, feyes=1, lean=0.7, pbell=1, ring=1, prints=1)),
        dict(scene="roof", text="You voted *pretend.* So you shut your eyes and breathe slow.", cam=[1.1, 1.25, 0.5, 0.45], sfx=["cloth"], p=dict(fig=1, feyes=1, bell=1, prints=1, lean=0.8, hand=1)),
        dict(scene="roof", text="The bell stops. Then... the skylight latch *clicks.*", cam=[1.3, 1.5, 0.5, 0.55], sfx=["latch"], p=dict(fig=[1, 0], prints=1, open=[0, 0.4])),
        dict(scene="roof", text="Cold air pours in. Snow lands on your blanket.", cam=[1.15, 1.3, 0.5, 0.65], amb="wind", p=dict(prints=1, open=[0.4, 1])),
        dict(scene="roof", text="Then... something drops onto the floor by your bed. *Bare feet.*", cam=[1.2, 1.4, 0.35, 0.6], flash=True, fx=["shake"], sfx=["thud_wood", "sting"],
             p=dict(prints=1, open=1, inside=[0, 1], feyes=[0, 1], lean=0.1)),
        dict(scene="roof", text="It leans over you. Its breath is *freezing.*", cam=[1.35, 1.6, 0.4, 0.6], fx=["red"], sfx=["steps_slow"], p=dict(prints=1, open=1, inside=1, feyes=1, lean=[0.1, 0.7])),
        dict(scene="roof", say="Santa's here, kiddo. Go to sleep.", radio=True, cam=[1.55, 1.8, 0.45, 0.6], fx=["red"], p=dict(prints=1, open=1, inside=1, feyes=1, lean=0.7)),
        dict(scene="stairview", text="Then, from the couch downstairs... *Dad's* real voice.", cam=[1.05, 1.2, 0.5, 0.6], amb="house", p=dict(tree=1, eyes=1)),
        dict(scene="stairview", say="Kiddo? Did you hear the bell too?", cam=[1.2, 1.35, 0.5, 0.62], p=dict(tree=1, eyes=1)),
        dict(scene="roof", text="The thing goes *still.* Then it sets Dad's bell on your pillow...", cam=[1.3, 1.5, 0.55, 0.7], fx=["red"], p=dict(prints=1, open=1, inside=1, feyes=1, lean=0.7, pbell=[0, 1])),
        dict(scene="roof", text="...and rings it *once.* Right next to your ear.", cam=[1.6, 1.85, 0.62, 0.78], fx=["red", "shake"], sfx=["bell"], p=dict(prints=1, open=1, inside=1, feyes=1, lean=0.7, pbell=1, ring=1)),
        dict(scene="roof", text="Dad's on the stairs now. And it hasn't moved.", cam=[1.35, 1.5, 0.5, 0.62], fx=["red"], sfx=["steps"], p=dict(open=1, inside=1, feyes=1, lean=0.7, pbell=1, prints=1), hold=0.3),
    ])

# Reel 30 - Pickle (horror, fresh Part 1, winning family-ritual shape; trends 18:50 "weird family holiday traditions" premise bank,
# our own ritual): every December 1st Dad hides one glass pickle deep in the tree, first to find it opens the first present, nobody
# touches it after. It's been moving one tier lower every night; tonight it's on the lowest branch facing the stairs, Dad is asleep in
# his chair beside the tree, and a long pale hand from inside the branches holds it. It whispers Dad's hunt line, "warmer, kiddo",
# though you haven't moved: it's the one getting closer. New noir scene `tree` (cached static layers). ~105 words, end=3.0, loop.
PICKLE = dict(
    slug="30-pickle", style="noir", title="Pickle", amb="house", amb_map=True, end=3.0,
    choice=(("GRAB IT", "hand"), ("WAKE DAD", "eye")),
    shots=[
        dict(scene="tree", hook="Don't grab the pickle. Dad's asleep, but it's moving.", card="DAD'S ASLEEP. IT MOVED.",
             cam=[1.4, 1.55, 0.55, 0.62], fx=["shake"], sfx=["glass"], p=dict(py=0.9, arm=1, sway=0.4)),
        dict(scene="tree", text="Every December first, Dad hides one glass pickle deep in the tree.", cam=[1.0, 1.12, 0.5, 0.45], sfx=["cloth"], p=dict(py=0.15)),
        dict(scene="tree", text="Find it first, and you open the first present. Nobody touches it after that.", cam=[1.5, 1.7, 0.46, 0.3], p=dict(py=0.15)),
        dict(scene="tree", text="Three nights ago, it was up by the star.", cam=[1.6, 1.8, 0.45, 0.27], sfx=["tick"], p=dict(py=0.15)),
        dict(scene="tree", text="Last night... halfway down.", cam=[1.6, 1.8, 0.49, 0.46], sfx=["tick"], p=dict(py=0.5)),
        dict(scene="tree", text="Tonight it's on the lowest branch. Facing the stairs. Facing *you.*", cam=[1.3, 1.6, 0.54, 0.64], sfx=["glass"], p=dict(py=0.9, sway=0.25)),
        dict(scene="tree", text="Dad's asleep in his chair, both hands on his chest.", cam=[1.25, 1.4, 0.75, 0.62], sfx=["snore"], p=dict(py=0.9)),
        dict(scene="tree", text="So who moved it?", cam=[1.3, 1.7, 0.45, 0.6], p=dict(py=0.9)),
        dict(scene="tree", text="Then... a long pale hand slides out of the branches and closes around it.", cam=[1.5, 1.75, 0.5, 0.64], flash=True, fx=["shake"], sfx=["cloth", "sting"],
             p=dict(py=0.9, arm=[0, 1], sway=0.3)),
        dict(scene="tree", say="Warmer, kiddo.", radio=True, cam=[1.6, 1.9, 0.42, 0.5], fx=["red"], p=dict(py=0.9, arm=1, teyes=[0, 1], ey=760)),
        dict(scene="tree", text="That's Dad's line when you hunt for it. Warmer means *closer.*", cam=[1.35, 1.5, 0.75, 0.64], fx=["red"], sfx=["snore"], p=dict(py=0.9, arm=1, teyes=1, ey=760)),
        dict(scene="tree", text="But you haven't moved...", cam=[1.5, 1.8, 0.42, 0.5], fx=["red"], p=dict(py=0.9, arm=1, teyes=1, ey=[760, 800])),
        dict(scene="tree", say="Warmer.", radio=True, cam=[1.8, 2.1, 0.42, 0.52], fx=["red", "shake"], sfx=["glass"], p=dict(py=0.9, arm=1, teyes=1, ey=800, sway=0.6)),
        dict(scene="tree", text="It's the one getting *closer.* And Dad's still snoring.", cam=[1.4, 1.55, 0.55, 0.62], fx=["red"], sfx=["snore"], p=dict(py=0.9, arm=1, teyes=1, ey=800, sway=0.4), hold=0.3),
    ])

# Reel 31 - Two Rings (horror, the Lullaby spin-off due Dec 12: Lullaby hit 2x median, so one spin-off in the same shape = a parent's
# private ritual over a phone call that something else knows). NEW location + look: a dark kitchen with a cream wall phone, a green
# caller-ID LCD, an answering machine, Mom asleep on the couch through the doorway. Ritual: Mom works nights; on her break she lets the
# house phone ring exactly twice = "love you, go to sleep", you never pick up. Tonight she's home sick, asleep on the couch, and the
# house phone rings: MOM CELL. Her phone is gone from her chest. Third ring (she never rings three), the machine picks up in her voice:
# "Sweetie, pick up. I'm in the kitchen." Behind you the pantry opens: something tall holding Mom's lit phone. Loop: back to the wall
# phone + sleeping Mom. New noir scene `landline` (cached static layers), sfx `ring`/`ring2`/`ring3`/`machine`. ~110 words, end=3.0.
RINGS = dict(
    slug="31-two-rings", style="noir", title="Two Rings", amb="house", amb_map=True, end=3.0,
    choice=(("PICK UP", "phone"), ("WAKE MOM", "eye")),
    shots=[
        dict(scene="landline", hook="Don't pick up. Mom's calling, but she's asleep right there.", card="MOM'S ASLEEP. SHE'S CALLING.",
             cam=[1.35, 1.5, 0.47, 0.33], fx=["shake"], sfx=["ring"], p=dict(ring=1, momphone=0, calls="RING 2")),
        dict(scene="landline", text="Mom works nights at the hospital.", cam=[1.0, 1.12, 0.5, 0.45], p=dict(mom=0, lcd=0.25, calls="")),
        dict(scene="landline", text="On her break, she lets the house phone ring twice.", cam=[1.0, 1.15, 0.5, 0.43], sfx=["ring2"],
             p=dict(view="id", ring=1, when="2:10 AM", calls="RING 2")),
        dict(scene="landline", text="Two rings means, love you, go to sleep. You never pick up.", cam=[1.5, 1.7, 0.33, 0.37], p=dict(mom=0, calls="RING 2")),
        dict(scene="landline", text="Tonight she's home sick, asleep on the couch.", cam=[1.6, 1.8, 0.7, 0.55], sfx=["cloth"], p=dict(momphone=0.5, lcd=0.25, calls="")),
        dict(scene="landline", text="At 11:40... the house phone rings.", cam=[1.3, 1.5, 0.4, 0.42], sfx=["ring"], p=dict(ring=1, momphone=0.5, calls="RING 1")),
        dict(scene="landline", text="Twice. *Mom cell.*", cam=[1.2, 1.35, 0.5, 0.43], sfx=["ring"], p=dict(view="id", ring=1, calls="RING 2")),
        dict(scene="landline", text="Her phone isn't on her chest anymore.", cam=[1.7, 1.95, 0.72, 0.55], p=dict(momphone=0, calls="RING 2")),
        dict(scene="landline", text="Then it rings a *third* time.", cam=[1.25, 1.45, 0.5, 0.43], sfx=["ring"], p=dict(view="id", ring=1, calls="RING 3")),
        dict(scene="landline", text="Mom never rings three.", cam=[1.15, 1.3, 0.45, 0.45], p=dict(momphone=0, calls="RING 3")),
        dict(scene="landline", text="The answering machine clicks on.", cam=[1.6, 1.85, 0.3, 0.52], sfx=["machine"], p=dict(momphone=0, calls="RING 3", machine=[0, 1])),
        dict(scene="landline", say="Sweetie, pick up. I'm in the kitchen.", radio=True, cam=[1.8, 2.0, 0.3, 0.53], fx=["red"], p=dict(momphone=0, calls="RING 3", machine=1)),
        dict(scene="landline", text="But you're alone in the kitchen...", cam=[1.2, 1.35, 0.4, 0.5], p=dict(momphone=0, calls="RING 3", machine=1)),
        dict(scene="landline", text="Then... the pantry door creaks open behind you.", cam=[1.2, 1.4, 0.5, 0.45], flash=True, fx=["shake"], sfx=["creak", "sting"],
             p=dict(view="pantry", open=[0, 1], figure=1, feyes=[0, 1], tphone=1)),
        dict(scene="landline", text="Something tall is holding *Mom's phone.*", cam=[1.5, 1.75, 0.6, 0.55], fx=["red"], sfx=["steps_slow"], p=dict(view="pantry", open=1, figure=1, feyes=1, tphone=1)),
        dict(scene="landline", say="Pick up, sweetie.", radio=True, cam=[1.7, 1.95, 0.53, 0.33], fx=["red"], p=dict(view="pantry", open=1, figure=1, feyes=1, tphone=1)),
        dict(scene="landline", text="And on the couch... Mom still hasn't woken up.", cam=[1.35, 1.5, 0.47, 0.33], fx=["red"], sfx=["ring"],
             p=dict(ring=1, momphone=0, calls="RING 4"), hold=0.3),
    ])

# Reel 32 - Lullaby Part 3 (TURN AROUND won the Part 2 vote; Lullaby P2 is our most-watched recent YouTube Short, 1,101 views).
# You turn around: your doorway is empty. Back on the call your self-view still shows it beside your ear (only the camera sees it).
# Mom sees it too and tells you to walk to the hall; her picture freezes, the call drops, and in the black glass of the dead screen
# its mouth opens. New: noir `bedroomdoor` (POV from your bed: your door open on a long black hall to a far moonlit window, whip-turn
# smear), videocall `ended` (dead screen = dim soft reflection of you + it, glass sheen, "Call ended"), sfx `hangup` + `glitch`.
LULL3 = dict(
    slug="32-lullaby", part=3, style="noir", title="Lullaby", amb="bedroom", amb_map=True, end=3.0,
    choice=(("RUN", "run"), ("CALL MOM", "phone")),
    shots=[
        dict(scene="videocall", hook="Don't look back. Mom saw it behind you before the call dropped.", card="ONLY THE SCREEN SEES IT",
             cam=[1.35, 1.5, 0.5, 0.42], fx=["shake"], sfx=["sting"], p=dict(ended=1, sing=0, door=1, fig=0, pdoor=1, pfig=1, peyes=1, plean=1, pmouth=0.3, clock=120)),
        # 2026-12-12 eyes review: these two beats were 4.2 s + 3.8 s of near-black -> four ~2 s shots, lifted exposure, new framings
        dict(scene="videocall", text="You voted *turn around.*", cam=[1.3, 1.45, 0.5, 0.5], p=dict(sing=0, door=1, fig=0, pdoor=1, pfig=1, peyes=1, plean=1, clock=100)),
        dict(scene="bedroomdoor", text="So you turn... slowly.", cam=[1.0, 1.12, 0.5, 0.5], sfx=["cloth"], p=dict(turn=[0, 1], door=1, lift=1)),
        dict(scene="bedroomdoor", text="Your door is open.", cam=[1.05, 1.2, 0.5, 0.55], p=dict(door=[0.75, 1], hall=1, lift=1)),
        dict(scene="bedroomdoor", text="The hall is black. *Nothing's* there.", cam=[1.45, 1.8, 0.52, 0.38], p=dict(door=1, hall=1, lift=1)),
        dict(scene="videocall", text="You look back at the call. In your little box... it's *still* right behind you.", cam=[1.45, 1.7, 0.55, 0.38], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(sing=0, door=1, fig=0, psz=[1.15, 2.0], pdoor=1, pfig=1, peyes=1, plean=1, clock=104)),
        dict(scene="videocall", text="It's leaning right over you. You can't feel a *thing.*", cam=[1.4, 1.6, 0.54, 0.4], fx=["red"], p=dict(sing=0, door=1, fig=0, psz=2.0, pdoor=1, pfig=1, peyes=1, plean=1, clock=107)),
        dict(scene="videocall", text="Mom sees it too. She stops *smiling.*", cam=[1.25, 1.4, 0.47, 0.4], p=dict(sing=0, door=1, fig=0, psz=1.15, pdoor=1, pfig=1, peyes=1, plean=1, clock=110)),
        dict(scene="videocall", say="Walk to the hall, baby. Don't look back.", radio=True, cam=[1.4, 1.6, 0.42, 0.42], p=dict(sing=0.6, door=1, fig=0, psz=1.15, pdoor=1, pfig=1, peyes=1, plean=1, clock=112)),
        dict(scene="videocall", text="Then her picture freezes...", cam=[1.25, 1.4, 0.45, 0.42], sfx=["glitch"], p=dict(sing=0, freeze=1, door=1, fig=0, psz=1.15, pdoor=1, pfig=1, peyes=1, plean=1, clock=115)),
        dict(scene="videocall", text="And the call *drops.*", cam=[1.1, 1.25, 0.5, 0.45], hold=0.3, sfx=["hangup"], p=dict(ended=[0, 1], sing=0, freeze=1, door=1, fig=0, pdoor=1, pfig=1, peyes=1, plean=1, clock=117)),
        dict(scene="videocall", text="In the black glass... its mouth *opens.*", cam=[1.5, 1.75, 0.5, 0.4], flash=True, fx=["shake", "red"], sfx=["sting"],
             p=dict(ended=1, sing=0, door=1, fig=0, pdoor=1, pfig=1, peyes=1, plean=1, pmouth=[0, 1], clock=120)),
        dict(scene="bedroomdoor", text="The hall is seven steps away. Mom said *walk.*", cam=[1.2, 1.4, 0.5, 0.45], fx=["red"], sfx=["steps_slow"], p=dict(door=1, hall=1, phone=0.4)),
        dict(scene="videocall", text="So do you run for it... or call Mom back?", cam=[1.35, 1.5, 0.5, 0.42], fx=["red"],
             p=dict(ended=1, sing=0, door=1, fig=0, pdoor=1, pfig=1, peyes=1, plean=1, pmouth=1, clock=120), hold=0.3),
    ])

# Reel 33 - Monthly Photo Part 2 (DELETE IT won the Part 1 vote; Monthly Photo had our best recent IG hold, 16.4 s, and 855 YouTube
# views). You delete tonight's photo; Dad starts typing in the album ("Don't delete them. It only stays in the pictures."); you scroll
# back and the pale thing is gone from all eleven months: it's out. Then one new photo uploads: the back of your head, this phone in
# your hands, its fingers on your shoulder, taken one second ago. Loop: back to that photo. New album states: delete action sheet,
# "Dad is typing", Dad's message bubble, empty (thing-less) months, the over-the-shoulder 'behind' photo. ~100 words, end=3.0.
PHOTO2 = dict(
    slug="33-monthly-photo", part=2, style="noir", title="Monthly Photo", amb="bedroom", end=3.0,
    choice=(("RUN", "run"), ("CALL DAD", "phone")),
    shots=[
        dict(scene="photos", hook="Don't turn around. Dad's album just took a photo of you.", card="TAKEN 1 SECOND AGO",
             cam=[1.35, 1.5, 0.55, 0.45], fx=["shake"], sfx=["shutter"], p=dict(view="photo", kind="behind", hand=1)),
        dict(scene="photos", text="You voted *delete.* So you hold your thumb on tonight's photo.", cam=[1.05, 1.18, 0.5, 0.5], sfx=["cloth"], p=dict(view="photo", kind="room", sheet=[0, 1])),
        dict(scene="photos", text="Delete photo... *gone.*", cam=[1.2, 1.35, 0.5, 0.6], sfx=["whoosh"], p=dict(view="photo", kind="room", sheet=1, press=[0, 1], deleted=[0, 1])),
        dict(scene="photos", text="Then, under the album... *Dad is typing.*", cam=[1.25, 1.45, 0.45, 0.72], sfx=["tick"], p=dict(view="grid", sel=-1, typing=1)),
        dict(scene="photos", text="Don't delete them. It only stays in the *pictures.*", cam=[1.3, 1.5, 0.48, 0.72], sfx=["ping"],
             p=dict(view="grid", sel=-1, msg="Don't delete them. It only stays in the pictures.", msgk=[0, 1])),
        dict(scene="photos", text="You scroll back to January. Just you... and the trees.", cam=[1.3, 1.6, [0.5, 0.6], 0.47], p=dict(view="photo", kind="drive", m=1, empty=1)),
        dict(scene="photos", text="April. *Empty.*", cam=[1.4, 1.6, 0.56, 0.42], sfx=["tick"], p=dict(view="photo", kind="drive", m=4, empty=1)),
        dict(scene="photos", text="November. No hand on your shoulder.", cam=[1.3, 1.55, 0.55, 0.47], sfx=["tick"], p=dict(view="photo", kind="drive", m=11, hand=1, empty=1)),
        dict(scene="photos", text="It's not in a single photo now... it's *out.*", cam=[1.1, 1.35, 0.5, 0.5], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(view="grid", sel=[0, 10], cleared=1)),
        dict(scene="photos", text="Then the album pings. One new photo.", cam=[1.3, 1.5, 0.62, 0.6], sfx=["ping"], p=dict(view="grid", sel=11, cleared=1, new=[0, 1], newkind="behind")),
        dict(scene="photos", text="The back of your head. This phone, in *your* hands.", cam=[1.1, 1.3, 0.5, 0.5], fx=["red"], p=dict(view="photo", kind="behind", hand=0)),
        dict(scene="photos", text="And on your shoulder... *its fingers.*", cam=[1.45, 1.75, 0.6, 0.5], flash=True, fx=["shake", "red"], sfx=["sting"],
             p=dict(view="photo", kind="behind", hand=1)),
        dict(scene="photos", say="Smile, kiddo.", radio=True, cam=[1.6, 1.85, 0.62, 0.5], fx=["red"], sfx=["shutter"], p=dict(view="photo", kind="behind", hand=1, flashk=[0, 0.3])),
        dict(scene="photos", text="Dad's still typing. Do you run... or call Dad?", cam=[1.35, 1.5, 0.55, 0.45], fx=["red"], p=dict(view="photo", kind="behind", hand=1, typing=1), hold=0.3),
    ])

ODK1 = dict(
    slug="34-only-dad-knows-knock", style="noir", title="Only Dad Knows #1", series="ONLY DAD KNOWS #1", amb="house", amb_map=True, end=3.0,
    choice=(("OPEN", "door"), ("HIDE", "hide")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment one word. open, or hide. Follow so Part 2 lands in your feed.",
    shots=[
        dict(scene="frontdoor", hook="Three knocks, then two. That's Dad's secret knock... and Dad is still at work.", card="DAD'S KNOCK. DAD'S AT WORK.",
             cam=[1.3, 1.45, 0.5, 0.5], fx=["shake"], sfx=["knock"], p=dict(knock=1, feet=1, peep=0.8)),
        dict(scene="phone", text="At 1:13 AM, your phone lights up.", sfx=["buzz"],
             p=dict(buzz=[1, 0], clock="1:13", msgs=[("Dad", "Stuck at the plant until 6. Don't open the door for anyone.")])),
        dict(scene="phone", text="It's *Dad.* Stuck at the plant until six.", sfx=["ping"],
             p=dict(mode="chat", contact="Dad", stamp="Today 1:13 AM", msgs=[("in", "Stuck at the plant until 6"), ("in", "Don't open the door for anyone.")])),
        dict(scene="phone", text="Don't open the door for *anyone.*", cam=[1.15, 1.3, 0.5, 0.55],
             p=dict(mode="chat", contact="Dad", stamp="Today 1:13 AM", msgs=[("in", "Stuck at the plant until 6"), ("in", "Don't open the door for anyone.")])),
        dict(scene="frontdoor", text="Then it knocks *again.*", cam=[1.0, 1.1, 0.5, 0.5], sfx=["knock"], p=dict(knock=1, feet=1, peep=0.8)),
        dict(scene="frontdoor", text="Three. Then *two.*", cam=[1.15, 1.3, 0.5, 0.55], sfx=["knock"], p=dict(knock=1, feet=1, peep=0.9)),
        dict(scene="frontdoor", say="Kiddo, I forgot my keys.", cam=[1.4, 1.6, 0.5, 0.45], p=dict(feet=1, peep=1.0)),
        dict(scene="frontdoor", text="But the last knock... came *half a second late.*", cam=[1.2, 1.4, 0.5, 0.5], flash=True, fx=["shake"], sfx=["knock", "sting"],
             p=dict(knock=1, feet=1, peep=1.0)),
        dict(scene="peephole", text="Dad *never* pauses.", cam=[1.0, 1.12, 0.5, 0.45], fx=["flicker"], p=dict(smile=[0.2, 0.8], eyes=0.6)),
        dict(scene="peephole", say="Open the door, kiddo.", cam=[1.1, 1.25, 0.5, 0.45], fx=["red"], sfx=["sting"], p=dict(smile=1, eyes=1, press=[0, 0.5])),
        dict(scene="frontdoor", text="It's *still* waiting.", cam=[1.3, 1.45, 0.5, 0.5], fx=["red"], p=dict(feet=1, peep=1.0), hold=0.4),
    ])

ODK1P2 = dict(
    slug="34-only-dad-knows-knock", part=2, style="noir", title="Only Dad Knows #1", series="ONLY DAD KNOWS #1, PART 2", amb="bedroom", end=3.0,
    choice=(("RUN", "run"), ("STAY STILL", "hide")), ask_foot="THE WINNER DECIDES PART 3",
    outro="Comment one word. run, or stay still. Follow so Part 3 lands in your feed.",
    shots=[
        dict(scene="underbed", hook="You hid under the bed. Now Dad's secret knock is coming from *under here.*", card="THE KNOCK IS UNDER HERE",
             cam=[1.3, 1.45, 0.5, 0.55], fx=["shake"], sfx=["knock"], p=dict(bag=0, door_light=0.8, eyes=0.4)),
        dict(scene="frontdoor", text="You voted *hide.* So you ran upstairs and slid under your bed.", cam=[1.05, 1.2, 0.5, 0.5], sfx=["whoosh"], p=dict(feet=1, peep=0.9)),
        dict(scene="underbed", text="The knocking stopped.", cam=[1.0, 1.1, 0.5, 0.5], p=dict(bag=0, door_light=1.0)),
        dict(scene="underbed", text="Then the front door... *clicked open.*", cam=[1.1, 1.25, 0.35, 0.6], sfx=["riser"], p=dict(bag=0, door_light=1.0)),
        dict(scene="underbed", text="Footsteps. Slow. Up the stairs.", cam=[1.2, 1.35, 0.35, 0.62], sfx=["tick"], p=dict(bag=0, door_light=1.0, feet=[0, 0.6])),
        dict(scene="underbed", say="Kiddo? I'm home.", cam=[1.3, 1.45, 0.4, 0.62], p=dict(bag=0, door_light=1.0, feet=0.8)),
        dict(scene="underbed", text="You hold your breath. The feet stop *at your bed.*", cam=[1.35, 1.55, 0.45, 0.62], p=dict(bag=0, door_light=1.0, feet=1)),
        dict(scene="underbed", text="Then, right beside your ear... three knocks.", cam=[1.2, 1.4, 0.6, 0.55], sfx=["knock"], fx=["shake"], p=dict(bag=0, door_light=1.0, feet=1)),
        dict(scene="underbed", text="Then... *two.*", cam=[1.35, 1.6, 0.6, 0.5], flash=True, fx=["shake"], sfx=["knock", "sting"], p=dict(bag=0, door_light=1.0, feet=1, eyes=1)),
        dict(scene="underbed", text="Not on the door. On the floor. *Under here.*", cam=[1.4, 1.7, 0.6, 0.5], fx=["red"], p=dict(bag=0, door_light=1.0, feet=1, eyes=1, head=[0.3, 1], grin=1)),
        dict(scene="underbed", say="Found you, kiddo.", cam=[1.55, 1.8, 0.6, 0.5], fx=["red"], sfx=["sting"], p=dict(bag=0, door_light=1.0, feet=1, eyes=1, head=1, grin=1)),
        dict(scene="underbed", text="It's still knocking. Do you run... or *stay still?*", cam=[1.3, 1.45, 0.5, 0.55], fx=["red"], p=dict(bag=0, door_light=0.8, feet=1, eyes=1, head=1, grin=1), hold=0.4),
    ])

# Reel 35 - Pickle Part 2 (WAKE DAD won the Part 1 vote: IG 2-0, YouTube 1-0; Pickle P1 is our most-viewed Reel, 1,465 IG views, 21 s
# avg watch, 26% skip). You wake Dad; his eyes go straight to the tree and he whispers that he hasn't hidden the pickle yet: it's
# still in a box in the attic (so every move this month was the thing's). The arm pulls back into the tree with the pickle, the
# lights die, and the voice inside flips the game: "Your turn to hide, kiddo." Last shot: two eyes in the branches at your height.
# Same `tree` scene (dadeyes, pk/arm tweens, lights down). Part 2 budget 55-92 words, end=3.0, loop to the hook framing.
PICKLE2 = dict(
    slug="30-pickle", part=2, style="noir", title="Pickle", series="GLASS PICKLE, PART 2", amb="house", amb_map=True, end=3.0,
    choice=(("RUN", "run"), ("HIDE", "hide")), ask_foot="THE WINNER DECIDES PART 3",
    outro="Comment one word. run, or hide. Follow so Part 3 lands in your feed.",
    shots=[
        dict(scene="tree", hook="You woke Dad. He never hid the pickle this year.", card="DAD NEVER HID IT",
             cam=[1.4, 1.55, 0.55, 0.62], fx=["shake"], sfx=["glass"], p=dict(py=0.9, arm=1, sway=0.4, dadeyes=0.7)),
        dict(scene="tree", text="You voted *wake Dad.* So you creep over to his chair.", cam=[1.0, 1.12, 0.6, 0.55], sfx=["steps_slow"], p=dict(py=0.9, arm=1)),
        dict(scene="tree", text="You shake his shoulder.", cam=[1.25, 1.4, 0.75, 0.62], sfx=["cloth"], p=dict(py=0.9, arm=1)),
        dict(scene="tree", text="His eyes open... and go straight to the tree.", cam=[1.45, 1.65, 0.72, 0.52], p=dict(py=0.9, arm=1, dadeyes=[0, 0.7])),
        dict(scene="tree", text="He grabs your wrist and whispers...", cam=[1.3, 1.45, 0.7, 0.6], sfx=["cloth"], p=dict(py=0.9, arm=1, dadeyes=0.7)),
        dict(scene="tree", text="I haven't hidden the pickle *yet.*", cam=[1.6, 1.8, 0.66, 0.52], p=dict(py=0.9, arm=1, dadeyes=0.7)),
        dict(scene="tree", text="It's still in a box. Up in the *attic.*", cam=[1.5, 1.7, 0.47, 0.6], sfx=["glass"], p=dict(py=0.9, arm=1, sway=0.2, dadeyes=0.7)),
        dict(scene="tree", text="Then... the arm slides back into the tree. *With the pickle.*", cam=[1.5, 1.75, 0.5, 0.64], flash=True, fx=["shake"], sfx=["cloth", "sting"],
             p=dict(py=0.9, arm=[1, 0], pk=[1, 0], sway=0.5, dadeyes=0.7)),
        dict(scene="tree", text="The lights go *out.*", cam=[1.05, 1.15, 0.5, 0.5], p=dict(py=0.9, pk=0, lights=[1, 0.15], dadeyes=0.7)),
        dict(scene="tree", say="Your turn to hide, kiddo.", radio=True, cam=[1.6, 1.9, 0.42, 0.6], fx=["red"], p=dict(py=0.9, pk=0, lights=0.15, teyes=[0, 1], ey=900, dadeyes=0.7)),
        dict(scene="tree", text="Two eyes in the tree. At *your* height. Run... or hide?", cam=[1.4, 1.55, 0.55, 0.62], fx=["red"], sfx=["snore"],
             p=dict(py=0.9, pk=0, lights=0.15, teyes=1, ey=900, dadeyes=0.7), hold=0.4),
    ])

ODK1P3 = dict(
    slug="34-only-dad-knows-knock", part=3, style="noir", title="Only Dad Knows #1", series="ONLY DAD KNOWS #1, PART 3", amb="house", amb_map=True, end=3.0,
    choice=(("OUTSIDE", "run"), ("GO BACK IN", "door")), ask_foot="THE WINNER DECIDES PART 4",
    outro="Comment one word. outside, or go back in. Follow so Part 4 lands in your feed.",
    shots=[
        dict(scene="frontdoor", hook="You ran. The front door was wide open... and Dad's keys were still in the lock.", card="DAD'S KEYS. NO DAD.",
             cam=[1.3, 1.45, 0.5, 0.5], fx=["shake"], sfx=["riser"], p=dict(door_open=1, peep=0.4)),
        dict(scene="underbed", text="You voted *run.* So you rolled out from under the bed.", cam=[1.05, 1.2, 0.5, 0.55], sfx=["whoosh"], p=dict(bag=0, door_light=1.0, feet=0)),
        dict(scene="stairs", text="Down the stairs. *Don't* look back.", cam=[1.0, 1.15, 0.5, 0.6], sfx=["tick"], p=dict(top_light=0.3)),
        dict(scene="frontdoor", text="The front door is wide open.", cam=[1.1, 1.25, 0.5, 0.5], p=dict(door_open=1, peep=0.4)),
        dict(scene="frontdoor", text="Dad's keys hang in the lock... with his *work badge.*", cam=[1.35, 1.6, 0.6, 0.55], sfx=["tick"], p=dict(door_open=1, peep=0.4)),
        dict(scene="frontdoor", text="He never forgot them. He was *here.*", cam=[1.2, 1.35, 0.5, 0.5], fx=["flicker"], p=dict(door_open=1, peep=0.4)),
        dict(scene="stairs", text="Then, from the top of the stairs...", cam=[1.1, 1.3, 0.5, 0.35], p=dict(top_light=0.2, figure=[0, 0.6])),
        dict(scene="stairs", text="Three knocks on the railing. Then... *two.*", cam=[1.3, 1.55, 0.5, 0.3], flash=True, fx=["shake"], sfx=["knock", "sting"], p=dict(top_light=0.2, figure=1, eyes=1)),
        dict(scene="stairs", say="Kiddo, you forgot to close the door.", cam=[1.5, 1.75, 0.5, 0.28], fx=["red"], sfx=["sting"], p=dict(top_light=0.2, figure=1, eyes=1, grin=1)),
        dict(scene="frontdoor", text="The street is empty. Do you go outside... or *back in?*", cam=[1.3, 1.45, 0.5, 0.5], fx=["red"], p=dict(door_open=1, peep=0.4), hold=0.4),
    ])

ODK2 = dict(
    slug="35-only-dad-knows-lullaby", style="noir", title="Only Dad Knows #2", series="ONLY DAD KNOWS #2", amb="bedroom", end=3.0,
    choice=(("HANG UP", "phone"), ("TELL HER", "eye")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment one word. hang up, or tell her. Follow so Part 2 lands in your feed.",
    shots=[
        dict(scene="videocall", hook="Mom sings two lines. You sing the third. Tonight, something sang it first.", card="YOUR LINE. NOT YOUR VOICE.",
             cam=[1.25, 1.45, 0.42, 0.36], fx=["shake"], sfx=["lullaby"], p=dict(sing=1, fig=1, mouth=1, door=1, notes=0.6, clock=64)),
        dict(scene="videocall", text="She's in a hotel, *four hundred* miles away.", cam=[1.0, 1.12, 0.5, 0.48], p=dict(sing=0.3, fig=0, door=0.25, clock=12)),
        dict(scene="videocall", text="Behind her, the bathroom door is *open.*", cam=[1.15, 1.35, [0.48, 0.38], 0.4], sfx=["lullaby"], p=dict(sing=1, door=[0.3, 1], notes=0.6, clock=41)),
        dict(scene="videocall", text="Something in the dark is mouthing the words *with* her.", cam=[1.5, 1.9, 0.3, 0.3], fx=["shake"], sfx=["sting"], p=dict(sing=1, door=1, fig=[0, 1], mouth=1, clock=47)),
        dict(scene="videocall", text="She stops after line... *two.*", cam=[1.4, 1.65, 0.55, 0.42], p=dict(sing=0, door=1, fig=1, mouth=0, clock=58)),
        dict(scene="videocall", say="And I'll be... in your room by morning.", radio=True, cam=[1.6, 2.0, 0.36, 0.3], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(sing=0, door=1, fig=1, mouth=1, lean=[0, 0.8], feyes=[0, 1], clock=61)),
        dict(scene="videocall", text="*Your* line. In *your* voice.", cam=[1.3, 1.55, 0.45, 0.35], fx=["red"], p=dict(sing=0, door=1, fig=1, lean=0.8, feyes=1, clock=64)),
        dict(scene="videocall", text="Mom *smiles.*", cam=[1.15, 1.35, 0.5, 0.42], fx=["red"], p=dict(sing=0.2, door=1, fig=1, lean=0.8, feyes=1, mouth=0.4, freeze=1, clock=68)),
        dict(scene="videocall", text="The real line says *home.*", cam=[1.4, 1.7, 0.36, 0.3], fx=["red"], p=dict(sing=0, door=1, fig=1, lean=0.8, feyes=1, clock=71)),
        dict(scene="videocall", text="It changed one word. Hang up... or *tell her?*", cam=[1.25, 1.45, 0.42, 0.36], fx=["red"], p=dict(sing=0, door=1, fig=1, mouth=1, feyes=1, clock=74), hold=0.4),
    ])

ODK3 = dict(
    slug="36-only-dad-knows-star", style="noir", title="Only Dad Knows #2", series="ONLY DAD KNOWS #2", amb="house", end=3.0,
    choice=(("FLIP IT", "hand"), ("WAKE DAD", "eye")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment one word. flip it, or wake dad. Follow so Part 2 lands in your feed.",
    shots=[
        dict(scene="tree", hook="Only Dad puts the star on the tree. Tonight it went up anyway.", card="NO LADDER. STAR'S UP.",
             cam=[1.35, 1.55, 0.36, 0.3], fx=["shake"], sfx=["sting"], p=dict(pk=0, star=1, starflip=1, tall=1, tall_eyes=1, reach=0)),
        dict(scene="tree", text="Every year he climbs the ladder and says *lights, kiddo.*", cam=[1.0, 1.12, 0.5, 0.45], p=dict(pk=0, star=0)),
        dict(scene="tree", text="He caught a cold. Asleep in his chair by *nine.*", cam=[1.3, 1.45, 0.78, 0.62], sfx=["snore"], p=dict(pk=0, star=0)),
        dict(scene="tree", text="At 12:20 AM, the star is *on top.*", cam=[1.4, 1.6, 0.4, 0.22], sfx=["steps_slow"], p=dict(pk=0, star=[0, 1])),
        dict(scene="tree", text="Next to the tree stands something tall enough... *to reach it.*", cam=[1.15, 1.35, 0.25, 0.4], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(pk=0, star=1, tall=[0, 1], reach=[1, 0.3])),
        dict(scene="tree", say="Lights, kiddo.", cam=[1.6, 1.9, 0.17, 0.13], fx=["red"], p=dict(pk=0, star=1, tall=1, tall_eyes=[0, 1], reach=0)),
        dict(scene="tree", text="Dad's voice. Dad's *asleep.*", cam=[1.3, 1.45, 0.78, 0.62], fx=["red"], sfx=["snore"], p=dict(pk=0, star=1, tall=1, tall_eyes=1)),
        dict(scene="tree", text="The star is... *upside down.* Flip it... or wake Dad?", cam=[1.35, 1.55, 0.36, 0.3], fx=["red"],
             p=dict(pk=0, star=1, starflip=[0, 1], tall=1, tall_eyes=1, reach=0), hold=0.4),
    ])

# Two Rings Part 2 (2026-12-16; Two Rings = 834 IG views, 5x the median of the last 10, no Part 2 yet; WAKE MOM won 1-0 on YouTube).
# You shake Mom awake; she whispers it has been calling HER in YOUR voice all week; your phone is gone from your pocket; the pantry
# thing is holding YOUR phone now, and the caller ID on the wall phone says YOUR CELL. Loops back to the caller-ID close-up.
RINGS2 = dict(
    slug="31-two-rings", part=2, style="noir", title="Two Rings", series="TWO RINGS, PART 2", amb="house", amb_map=True, end=3.0,
    choice=(("PICK UP", "phone"), ("RUN", "run")), ask_foot="THE WINNER DECIDES PART 3",
    outro="Comment one word. pick up, or run. Follow so Part 3 lands in your feed.",
    shots=[
        dict(scene="landline", hook="Don't pick up. Your own phone is calling the house.", card="YOUR PHONE. CALLING HOME.",
             cam=[1.3, 1.36, 0.5, 0.36], fx=["shake"], sfx=["ring"], p=dict(view="id", ring=1, who="YOUR CELL", when="11:52 PM", calls="RING 5")),
        dict(scene="landline", text="You voted *wake Mom.* So you ran to the couch.", cam=[1.0, 1.12, 0.55, 0.5], sfx=["steps_slow"], p=dict(momphone=0, calls="RING 3")),
        dict(scene="landline", text="You shook her. She didn't move.", cam=[1.6, 1.8, 0.66, 0.56], sfx=["cloth"], p=dict(momphone=0, calls="RING 3", lcd=0.4)),
        dict(scene="landline", text="The phone rang a *fourth* time.", cam=[1.25, 1.4, 0.45, 0.42], sfx=["ring"], p=dict(ring=1, momphone=0, calls="RING 4")),
        dict(scene="landline", text="Then her eyes snapped open...", cam=[1.8, 2.0, 0.66, 0.56], p=dict(momphone=0, momeyes=[0, 1], calls="RING 4")),
        dict(scene="landline", say="Don't answer.", voice="mom", cam=[1.9, 2.1, 0.66, 0.56], fx=["red"], p=dict(momphone=0, momeyes=1, calls="RING 4")),
        dict(scene="landline", say="All week, it's been calling me... in your voice.", voice="mom", cam=[1.35, 1.5, 0.55, 0.5], fx=["red"], sfx=["ring"],
             p=dict(ring=1, momphone=0, momeyes=1, calls="RING 4")),
        dict(scene="landline", text="You reach for your pocket. Your phone is *gone.*", cam=[1.15, 1.3, 0.5, 0.5], sfx=["cloth"], p=dict(momphone=0, momeyes=1, calls="RING 4")),
        dict(scene="landline", text="The pantry door creaks... It's holding *your* phone now.", cam=[1.2, 1.4, 0.5, 0.45], flash=True, fx=["shake"], sfx=["creak", "sting"],
             p=dict(view="pantry", open=[0, 1], figure=1, feyes=[0, 1], tphone=1)),
        dict(scene="landline", text="The screen says... *your* cell.", cam=[1.1, 1.18, 0.5, 0.4], fx=["red"], sfx=["ring"],
             p=dict(view="id", ring=1, who="YOUR CELL", when="11:52 PM", calls="RING 5")),
        dict(scene="landline", text="Pick up... or run?", cam=[1.2, 1.26, 0.5, 0.36], fx=["red"],
             p=dict(view="id", ring=1, who="YOUR CELL", when="11:52 PM", calls="RING 5"), hold=0.4),
    ])

# Glass Pickle Part 3 (2026-12-16 05:50 UTC; Pickle P2 = 441 IG views = 2.5x median). Vote RUN/HIDE was 0-0, so the plan's HIDE path:
# you and Dad crouch behind his armchair (NEW hiding view of the tree scene: chair back in the foreground, Dad peeking, finger to lips).
# Something in the tree counts down hide-and-seek in Dad's voice while Dad's mouth is shut. Dad whispers the lore (his OWN voice, new
# voice.py kind "dad"): the pickle was never a game, he hides it every year so IT has something to find. This year he forgot.
# Lights come back on branch by branch toward the chair; fingers curl over the chair back; "Warmer, kiddo." Vote ATTIC / STAY HIDDEN.
# Loops to the hook framing (behind the chair).
PICKLE3 = dict(
    slug="30-pickle", part=3, style="noir", title="Pickle", series="GLASS PICKLE, PART 3", amb="house", amb_map=True, end=3.0,
    choice=(("ATTIC", "run"), ("STAY HIDDEN", "hide")), ask_foot="THE WINNER DECIDES PART 4",
    outro="Comment one word. attic, or stay hidden. Follow so Part 4 lands in your feed.",
    shots=[
        dict(scene="tree", hook="Don't breathe. Dad's beside you, but his voice is counting.", card="DAD'S HERE. HIS VOICE COUNTS.",
             cam=[1.35, 1.5, 0.5, 0.62], fx=["shake"], sfx=["cloth"], p=dict(dad=0, pk=0, lights=0.45, hide=1, dadhide=1, dadlook=1, teyes=1, ey=900)),
        dict(scene="tree", text="You voted *hide.* You and Dad hide behind his chair.", cam=[1.0, 1.12, 0.5, 0.55], sfx=["steps_slow"],
             p=dict(dad=0, pk=0, lights=0.45, hide=1, dadhide=1, dadlook=1)),
        dict(scene="tree", say="Ten... nine... eight...", radio=True, cam=[1.6, 1.85, 0.4, 0.56], fx=["red"], p=dict(dad=0, pk=0, lights=0.45, teyes=[0, 1], ey=900)),
        dict(scene="tree", text="That's *Dad's* voice. But Dad's mouth is shut.", cam=[1.7, 1.9, 0.56, 0.78], p=dict(dad=0, pk=0, lights=0.45, hide=1, dadhide=1, dadlook=1)),
        dict(scene="tree", say="The pickle was never a game.", voice="dad", cam=[1.45, 1.6, 0.55, 0.74], p=dict(dad=0, pk=0, lights=0.45, hide=1, dadhide=1, dadlook=1)),
        dict(scene="tree", say="Every year I hide it... so it has something to find.", voice="dad", cam=[1.2, 1.35, 0.45, 0.6], sfx=["glass"],
             p=dict(dad=0, pk=0, lights=0.45, hide=1, dadhide=1, dadlook=1, teyes=1, ey=900)),
        dict(scene="tree", text="This year... he forgot.", cam=[1.1, 1.25, 0.42, 0.5], p=dict(dad=0, pk=0, lights=0.45, teyes=1, ey=900)),
        dict(scene="tree", say="Two... one.", radio=True, cam=[1.8, 2.05, 0.4, 0.56], fx=["red"], p=dict(dad=0, pk=0, lights=0.45, teyes=[1, 0], ey=900)),
        dict(scene="tree", text="The lights come back on... branch by branch, toward the chair.", cam=[1.0, 1.15, 0.45, 0.5], sfx=["tick"],
             p=dict(dad=0, pk=0, lights=1.0, lightsrun=[0, 1], hide=1, dadhide=1, dadlook=1)),
        dict(scene="tree", text="Then... long fingers curl over the top of the chair.", cam=[1.5, 1.75, 0.7, 0.58], flash=True, fx=["shake"], sfx=["cloth", "sting"],
             p=dict(dad=0, pk=0, lights=1.0, hide=1, dadhide=1, dadlook=1, curl=[0, 1])),
        dict(scene="tree", say="Warmer, kiddo.", cam=[1.6, 1.8, 0.7, 0.6], fx=["red", "shake"], p=dict(dad=0, pk=0, lights=1.0, hide=1, dadhide=1, dadlook=1, curl=1)),
        dict(scene="tree", text="The pickle is in the attic. Run for it... or stay hidden?", cam=[1.35, 1.5, 0.5, 0.62], fx=["red"], sfx=["snore"],
             p=dict(dad=0, pk=0, lights=1.0, hide=1, dadhide=1, dadlook=1, curl=1), hold=0.4),
    ])

# Window Heart Part 1 (2026-12-16 07:45 UTC; fresh Part 1 from plan.md, the winning shape: Mom's private ritual + Mom ASLEEP in frame 1
# + one household thing as the hero). New noir scene `fogwindow` (fogged bedroom window lit from two floors below by a sodium
# streetlight, your doorway open across the hall to Mom asleep by her nightlight). Ritual: after her late shift Mom draws a heart on
# your foggy window from outside, you draw one back from inside. Tonight she's home sick and asleep... and a heart squeaks onto the
# glass two floors up. Then a second heart, on the INSIDE, next to your pillow, a long hand pressed flat on the glass. It asks for
# your heart back in a whisper. Vote DRAW BACK / WAKE MOM. Loops to the hook framing.
HEART = dict(
    slug="37-window-heart", part=1, style="noir", title="Window Heart", series="WINDOW HEART, PART 1", amb="bedroom", amb_map=True, end=3.0,
    choice=(("DRAW BACK", "hand"), ("WAKE MOM", "eye")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment one word. draw back, or wake Mom. Follow so Part 2 lands in your feed.",
    shots=[
        dict(scene="fogwindow", hook="Don't draw one back. Mom's asleep, but the heart is still drawing.", card="MOM'S ASLEEP. IT'S DRAWING.",
             cam=[1.3, 1.38, 0.515, 0.36], fx=["shake"], sfx=["squeak"], p=dict(heart=[0.8, 1.0], finger=1, mom=1)),
        dict(scene="fogwindow", text="When Mom gets home from work, she draws a heart on your window.", cam=[1.05, 1.15, 0.6, 0.42], sfx=["squeak"],
             p=dict(heart=[0, 1], finger=1, mom=0)),
        dict(scene="fogwindow", text="You draw one back... from inside.", cam=[1.7, 1.85, 0.53, 0.56], sfx=["squeak"], p=dict(heart=1, mine=[0, 1], mom=0)),
        dict(scene="fogwindow", text="Tonight she's home sick, fast asleep across the hall.", cam=[2.0, 2.2, 0.22, 0.57], p=dict(mom=1)),
        dict(scene="fogwindow", text="At 2:10, a heart squeaks onto your *second-floor* window.", cam=[1.45, 1.6, 0.66, 0.36], sfx=["squeak"], p=dict(heart=[0, 1], finger=1, mom=1)),
        dict(scene="fogwindow", text="The finger stops... and taps. Twice.", cam=[1.9, 2.1, 0.67, 0.33], sfx=["tap_glass"], p=dict(heart=1, finger=1, tap=[0, 1], mom=1)),
        dict(scene="fogwindow", text="Then... a second heart. On the *inside.*", cam=[1.35, 1.55, 0.74, 0.6], flash=True, fx=["shake"], sfx=["squeak", "sting"],
             p=dict(heart=1, heart2=[0, 1], hand2=[0.2, 1], drip=[0, 0.6], mom=1)),
        dict(scene="fogwindow", text="Right next to your pillow.", cam=[1.7, 1.9, 0.78, 0.66], p=dict(heart=1, heart2=1, hand2=1, drip=[0.6, 1], mom=1)),
        dict(scene="fogwindow", say="Draw one back, sweetie.", cam=[1.45, 1.6, 0.7, 0.58], fx=["red"], p=dict(heart=1, heart2=1, hand2=1, drip=1, mom=1)),
        dict(scene="fogwindow", text="Draw one back... or wake Mom?", cam=[1.3, 1.36, 0.515, 0.36], fx=["red"],
             p=dict(heart=1, heart2=1, hand2=[1, 0], drip=1, mom=1), hold=0.4),
    ])

# Stair Count Part 1 (2026-12-16 11:50 UTC; fresh Part 1 in the winning shape: Dad's private ritual + Dad ASLEEP in frame 1 + one
# household thing as the hero). New noir scene `stairwell` (POV from your bedroom doorway looking DOWN your stairs, the TV at the bottom
# the one cold light, Dad asleep on the couch below). Ritual: Dad counts the 13 stairs out loud on his way to bed so you know it's him.
# Tonight he's snoring on the couch... and his voice is counting up the stairs. It reaches thirteen, goes silent, then says "Fourteen."
# Fourteen is your bedroom floor: long fingers curl over your top step. Vote SHUT / YELL. Loops to the hook framing.
STAIRS = dict(
    slug="39-stair-count", part=1, style="noir", title="Stair Count", series="STAIR COUNT, PART 1", amb="house", amb_map=True, end=3.0,
    choice=(("SHUT THE DOOR", "hand"), ("YELL FOR DAD", "eye")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment one word. shut, or yell. Follow so Part 2 lands in your feed.",
    shots=[
        dict(scene="stairwell", hook="Don't open your door. Dad's asleep, but someone's counting his stairs.", card="13 STAIRS. IT SAID 14.",
             cam=[1.3, 1.38, 0.54, 0.42], fx=["shake"], sfx=["creak"], p=dict(dad=1, fig=1, climb=[0.50, 0.56], eyes=0.8, door=0.5)),
        dict(scene="stairwell", text="Every night, Dad counts the stairs out loud on his way up.", cam=[1.0, 1.12, 0.5, 0.55], sfx=["steps"], p=dict(dad=0, fig=0)),
        dict(scene="stairwell", text="Thirteen. Every single night.", cam=[1.15, 1.3, 0.5, 0.7], p=dict(dad=0, fig=0)),
        dict(scene="stairwell", text="Tonight he fell asleep in front of the TV.", cam=[1.9, 2.1, 0.7, 0.37], sfx=["snore"], p=dict(dad=1, fig=0)),
        dict(scene="stairwell", say="One... two... three...", voice="dad", cam=[1.5, 1.65, 0.55, 0.42], sfx=["creak"], p=dict(dad=1, fig=1, climb=[0.0, 0.12], eyes=0.4)),
        dict(scene="stairwell", text="Dad's voice. But Dad is still *snoring.*", cam=[1.6, 1.8, 0.64, 0.38], sfx=["snore"],
             p=dict(dad=1, fig=1, climb=[0.12, 0.25], eyes=0.6)),
        dict(scene="stairwell", say="Eleven... twelve... thirteen.", voice="dad", cam=[1.2, 1.4, 0.5, 0.6], sfx=["creak", "cloth"], p=dict(dad=1, fig=1, climb=[0.55, 0.92], eyes=1, door=[0.0, 0.6])),
        dict(scene="stairwell", text="Then... silence.", cam=[1.0, 1.05, 0.5, 0.6], p=dict(dad=1, fig=0, door=0.6), hold=0.3),
        dict(scene="stairwell", say="Fourteen.", voice="dad", cam=[1.3, 1.5, 0.5, 0.78], flash=True, fx=["shake"], sfx=["sting"], p=dict(dad=1, fig=0, fingers=[0, 1], door=0.6)),
        dict(scene="stairwell", text="There is no fourteenth stair.", cam=[1.2, 1.3, 0.5, 0.75], p=dict(dad=1, fig=0, fingers=1, door=0.6)),
        dict(scene="stairwell", text="Fourteen... is your bedroom floor.", cam=[1.25, 1.4, 0.5, 0.8], fx=["red", "shake"], sfx=["cloth"], p=dict(dad=1, fig=0, fingers=1, peek=[0, 1], door=0.6)),
        dict(scene="stairwell", text="Shut the door... or yell for Dad?", cam=[1.3, 1.36, 0.54, 0.42], fx=["red"],
             p=dict(dad=1, fig=1, climb=0.56, eyes=0.8, door=0.5), hold=0.4),
    ])

# Door Seventeen Part 1 (2026-12-16 14:50 UTC; fresh Part 1 in the top-3 shape: Mom's private morning ritual + Mom ASLEEP in frame 1 +
# one household object as the hero). New noir scene `advent` (your bedroom wall at 3 AM: a cardboard advent calendar lit from below by
# your moon nightlight, Mom asleep in the armchair by your bed). Ritual: every morning Mom lets you open one little door. Sixteen so far.
# Tonight the doors start clicking open on their own; door 17's chocolate is gone and the cardboard is bitten through FROM INSIDE;
# doors race to 23, silence, the big door 24 opens: an eye, and grey fingers pointing at Mom. Vote TAPE IT / WAKE MOM. Loops to the hook.
ADVENT = dict(
    slug="40-door-seventeen", part=1, style="noir", title="Door Seventeen", series="DOOR 17, PART 1", amb="house", amb_map=True, end=3.0,
    choice=(("TAPE IT SHUT", "hand"), ("WAKE MOM", "eye")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment one word. tape, or wake. Follow so Part 2 lands in your feed.",
    shots=[
        dict(scene="advent", hook="Don't open door 17. Mom's asleep, but the calendar is opening itself.", card="DOOR 17 OPENED ITSELF.",
             cam=[1.3, 1.4, 0.36, 0.64], fx=["shake"], sfx=["latch"], p=dict(opened=16, d17=1, bite=1, peer=1, mom=1)),
        dict(scene="advent", text="Every morning, Mom lets you open one door. Sixteen so far.", cam=[1.0, 1.1, 0.5, 0.45], sfx=["cloth"], p=dict(opened=16, d17=0, mom=1)),
        dict(scene="advent", text="Tonight she fell asleep in your chair.", cam=[1.8, 2.0, 0.3, 0.8], sfx=["snore"], p=dict(opened=16, d17=0, mom=1)),
        dict(scene="advent", text="At three AM... click.", cam=[1.4, 1.55, 0.35, 0.6], sfx=["latch"], p=dict(opened=16, d17=[0, 1], mom=1)),
        dict(scene="advent", text="Door seventeen swings open. By itself.", cam=[1.9, 2.1, 0.28, 0.59], p=dict(opened=16, d17=1, mom=1)),
        dict(scene="advent", text="The chocolate's gone. Bitten through... from the *inside.*", cam=[2.3, 2.6, 0.28, 0.59], fx=["red"], sfx=["cloth"],
             p=dict(opened=16, d17=1, bite=[0.3, 1], peer=[0, 1], mom=1)),
        dict(scene="advent", text="Click. Eighteen. Click. Nineteen.", cam=[1.5, 1.6, 0.5, 0.62], sfx=["latch", "latch"], p=dict(opened=16, d17=1, bite=1, upto=[17, 19], mom=1)),
        dict(scene="advent", text="Twenty, twenty-one, twenty-two, twenty-three.", cam=[1.3, 1.45, 0.5, 0.6], fx=["shake"], sfx=["latch", "latch", "latch"],
             p=dict(opened=16, d17=1, bite=1, upto=[19, 23], mom=1, shake=0.6)),
        dict(scene="advent", text="Then... silence.", cam=[1.0, 1.05, 0.5, 0.5], p=dict(opened=16, d17=1, bite=1, upto=23, mom=1), hold=0.3),
        dict(scene="advent", text="The big door... twenty-four.", cam=[1.5, 1.7, 0.5, 0.25], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(opened=16, d17=1, bite=1, upto=23, d24=[0, 1], eye=[0, 1], mom=1)),
        dict(scene="advent", text="Just an eye... looking at *Mom.*", cam=[1.7, 1.9, 0.48, 0.24], fx=["red"], sfx=["cloth"],
             p=dict(opened=16, d17=1, bite=1, upto=23, d24=1, eye=1, fingers=[0, 1], mom=1)),
        dict(scene="advent", text="Tape it shut... or wake Mom?", cam=[1.3, 1.36, 0.36, 0.64], fx=["red"],
             p=dict(opened=16, d17=1, bite=1, peer=1, upto=23, d24=1, eye=1, fingers=1, mom=1), hold=0.4),
    ])

# Night Drive Part 1 (2026-12-16 15:50 UTC; fresh Part 1 in the winning shape: Mom's private ritual + Mom ASLEEP in frame 1 + one
# household thing as the hero, here the rear-view mirror). New noir scene `backseat` (POV from the back seat on a snowy highway at night,
# dashboard glow the one warm key, wipers + lane dashes + snow rushing at us, Mom asleep against the passenger window, the driver from
# behind). Ritual: driving home from Grandma's, Mom finds you in the mirror and blinks twice = almost home; you blink back. Tonight you
# wake up on the highway, Mom asleep in the passenger seat... and the car is still moving. Two eyes in the mirror blink twice. Vote
# BLINK BACK / GRAB THE WHEEL. Loops to the hook framing. Car ambience bed (engine harmonics, tyres on snow, wipers synced to picture).
DRIVE = dict(
    slug="41-night-drive", part=1, style="noir", title="Night Drive", series="NIGHT DRIVE, PART 1", amb="car", amb_map=True, end=3.0,
    choice=(("BLINK BACK", "eye"), ("GRAB THE WHEEL", "hand")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment one word. blink, or wheel. Follow so Part 2 lands in your feed.",
    shots=[
        dict(scene="backseat", hook="Don't look in the mirror. Mom's asleep, but someone's driving.", card="MOM'S ASLEEP. WHO'S DRIVING?",
             cam=[1.3, 1.38, 0.47, 0.28], fx=["shake"], sfx=["cloth"], p=dict(it=1, tall=1, mom=1, meyes=1)),
        dict(scene="backseat", text="Driving home from Grandma's, Mom finds you in the mirror.", cam=[1.7, 1.85, 0.5, 0.27], p=dict(it=0, tall=0, mom=0, meyes=1)),
        dict(scene="backseat", text="Two blinks means almost home. You blink back.", cam=[2.0, 2.15, 0.5, 0.26], p=dict(it=0, tall=0, mom=0, meyes=1, blinks=[0, 1])),
        dict(scene="backseat", text="Tonight you wake up on the highway.", cam=[1.0, 1.1, 0.5, 0.5], sfx=["cloth"], p=dict(it=1, tall=1, mom=1, meyes=0)),
        dict(scene="backseat", text="Mom's asleep against her window.", cam=[2.0, 2.2, 0.76, 0.39], p=dict(it=1, tall=1, mom=1, meyes=0)),
        dict(scene="backseat", text="The car is still *moving.*", cam=[1.5, 1.7, 0.33, 0.42], p=dict(it=1, tall=1, mom=1, meyes=0, speed=1.3)),
        dict(scene="backseat", text="In the mirror... two eyes find yours.", cam=[1.8, 2.0, 0.5, 0.27], p=dict(it=1, tall=1, mom=1, meyes=[0, 1])),
        dict(scene="backseat", text="They blink. *Twice.*", cam=[2.1, 2.3, 0.5, 0.26], flash=True, fx=["shake"], sfx=["sting"], p=dict(it=1, tall=1, mom=1, meyes=1, blinks=[0, 1])),
        dict(scene="backseat", say="Almost home, sweetie.", voice="mom", cam=[1.9, 2.15, 0.5, 0.5], fx=["red"], p=dict(it=1, tall=1, mom=1, meyes=1, hand=1)),
        dict(scene="backseat", text="Then Mom's eyes snap open.", cam=[2.0, 2.2, 0.76, 0.39], sfx=["cloth"], p=dict(it=1, tall=1, mom=1, meyes=1, momeyes=[0, 1])),
        dict(scene="backseat", say="Who's driving?", voice="mom", cam=[1.25, 1.4, 0.5, 0.37], fx=["red", "shake"],
             p=dict(it=1, tall=1, mom=1, meyes=1, momeyes=1, look=1, turn=[0, 1])),
        dict(scene="backseat", text="Blink back... or grab the wheel?", cam=[1.3, 1.36, 0.47, 0.28], fx=["red"],
             p=dict(it=1, tall=1, mom=1, meyes=1, momeyes=1, look=1, turn=[1, 0]), hold=0.4),
    ])

# Music Box Part 1 (2026-12-16 21:00 UTC; fresh Part 1 in the top-3 shape: Grandma's private bedtime ritual + Grandma ASLEEP in frame 1 +
# one household object as the hero). New noir scene `musicbox` (your bedroom at 2:20 AM: Grandma asleep in her rocking chair under the
# moon window, the dresser across the room with her walnut music box open, lid mirror, little dancer, brass key). Ritual: every night she
# gives the key three turns, the song plays once and stops on the last note. Tonight she fell asleep first. At 2:20 the key turns by
# itself... four turns. A long grey hand from behind the dresser; the song plays past the end; the dancer turns to Grandma; Grandma,
# eyes still shut: "That's not my song." Vote CLOSE THE LID / WAKE GRANDMA. Loops to the hook framing.
MUSICBOX = dict(
    slug="42-music-box", part=1, style="noir", title="Music Box", series="MUSIC BOX, PART 1", amb="bedroom", amb_map=True, end=3.0,
    choice=(("CLOSE THE LID", "hand"), ("WAKE GRANDMA", "eye")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment one word. close, or wake. Follow so Part 2 lands in your feed.",
    shots=[
        dict(scene="musicbox", hook="Only your grandma turns this key. She's asleep, and it's turning.", card="SOMETHING'S TURNING THE KEY.",
             cam=[1.3, 1.4, 0.6, 0.58], fx=["shake"], sfx=["ratchet"], p=dict(play=0.4, turn=[3.0, 3.6], hand=1, gma=1)),
        dict(scene="musicbox", text="Every night, Grandma gives it three turns.", cam=[1.6, 1.75, 0.72, 0.57], sfx=["ratchet3"],
             p=dict(play=0, turn=[0, 3], gma=0)),
        dict(scene="musicbox", text="The song plays once, then stops.", cam=[2.0, 2.2, 0.74, 0.52], sfx=["musicbox"], p=dict(play=1, turn=3, gma=0)),
        dict(scene="musicbox", text="Tonight she fell asleep first.", cam=[1.8, 2.0, 0.24, 0.62], sfx=["creak"], p=dict(play=0, turn=0, gma=1, rock=0.6)),
        dict(scene="musicbox", text="At two twenty... it turns by itself.", cam=[1.5, 1.65, 0.66, 0.56], sfx=["ratchet"], p=dict(play=0, turn=[0, 1], gma=1)),
        dict(scene="musicbox", text="One. Two. Three.", cam=[2.2, 2.4, 0.84, 0.57], sfx=["ratchet3"], p=dict(play=0, turn=[1, 3], gma=1)),
        dict(scene="musicbox", text="Then... *four.*", cam=[1.9, 2.1, 0.84, 0.56], flash=True, fx=["shake"], sfx=["sting"], p=dict(play=0, turn=[3, 4], hand=[0.3, 1], gma=1)),
        dict(scene="musicbox", text="A long grey hand, from behind the dresser.", cam=[1.7, 1.9, 0.86, 0.5], fx=["red"], sfx=["cloth"], p=dict(play=0.3, turn=4, hand=1, gma=1, peek=[0, 1])),
        dict(scene="musicbox", text="The song plays past the end.", cam=[1.4, 1.55, 0.6, 0.55], sfx=["musicbox_wrong"], p=dict(play=1, turn=4, hand=1, gma=1)),
        dict(scene="musicbox", text="The dancer turns... to face Grandma.", cam=[2.3, 2.5, 0.74, 0.5], fx=["red"], p=dict(play=0.6, face=[0, 1], turn=4, hand=1, gma=1, mirror=[0, 1])),
        dict(scene="musicbox", text="Grandma's eyes stay shut. Her lips move.", cam=[2.1, 2.3, 0.24, 0.56], p=dict(play=0, face=1, turn=4, hand=1, gma=1, lips=0.4)),
        dict(scene="musicbox", say="That's not my song.", voice="grandma", cam=[1.9, 2.1, 0.25, 0.56], fx=["red", "shake"], p=dict(play=0, face=1, turn=4, hand=1, gma=1, lips=1)),
        dict(scene="musicbox", text="Close the lid... or wake Grandma?", cam=[1.3, 1.36, 0.6, 0.58], fx=["red"],
             p=dict(play=0.4, face=1, turn=[4, 4.6], hand=1, gma=1, mirror=1), hold=0.4),
    ])

# Paper Star Part 1 (2026-12-16 23:30 UTC run; fresh Part 1 in the top-3 shape: Mom's private ritual + Mom AWAY (night shift, her
# sticky-note heart in frame 1) + one household object (the tooth cup / the paper star). Hook formula = timestamp (breaks the
# dont-asleep-but streak). New noir scene `toothpillow` (your bed at 3:10 AM from your pillow). Ritual: when you lose a tooth, Mom folds
# a dollar into a paper star and draws a heart on one point. Tonight she's on a night shift. At 3:10 the cup tips over; a long grey hand
# creeps over the mattress edge and under your pillow; paper crinkles; a star with her heart... inside, a tooth that isn't yours.
# Vote CHECK UNDER THE BED / CALL MOM. Loops to the hook framing.
TOOTH = dict(
    slug="43-paper-star", part=1, style="noir", title="Paper Star", series="PAPER STAR, PART 1", amb="bedroom", amb_map=True, end=3.0,
    choice=(("CHECK", "eye"), ("CALL MOM", "phone")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment one word. check, or call. Follow so Part 2 lands in your feed.",
    shots=[
        dict(scene="toothpillow", hook="3:10 AM. Mom's at work, but something took your tooth.", card="MOM'S AT WORK. WHO TOOK IT?",
             cam=[1.3, 1.4, 0.4, 0.72], fx=["shake"], sfx=["cloth"], p=dict(tooth=0, tip=1, fingers=[0.55, 0.8], lift=0.3)),
        dict(scene="toothpillow", text="Lose a tooth, and Mom folds a dollar into a paper star.", cam=[1.6, 1.75, 0.22, 0.86], sfx=["paper"],
             p=dict(tooth=1, star=1)),
        dict(scene="toothpillow", text="She draws a heart on one point.", cam=[2.3, 2.5, 0.21, 0.86], p=dict(tooth=1, star=1, heart=[0, 1])),
        dict(scene="toothpillow", text="Tonight she's on a night shift.", cam=[1.5, 1.65, 0.6, 0.45], sfx=["creak"], p=dict(tooth=1)),
        dict(scene="toothpillow", text="At three ten... the cup tips over.", cam=[2.0, 2.2, 0.2, 0.58], sfx=["cup_tip"], p=dict(tooth=[1, 0], tip=[0, 1])),
        dict(scene="toothpillow", text="Your pillow lifts. *Just an inch.*", cam=[1.5, 1.7, 0.62, 0.8], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(tooth=0, tip=1, fingers=[0.3, 1], lift=[0, 1])),
        dict(scene="toothpillow", text="Long grey fingers slide underneath.", cam=[1.8, 2.0, 0.5, 0.8], fx=["red"], sfx=["cloth"],
             p=dict(tooth=0, tip=1, fingers=1, lift=1)),
        dict(scene="toothpillow", text="Paper crinkles. A star... with her heart.", cam=[2.0, 2.2, 0.22, 0.86], sfx=["paper"], p=dict(tooth=0, tip=1, star=[0, 1], fingers=[1, 0], lift=[1, 0])),
        dict(scene="toothpillow", text="Inside... a tooth. It isn't *yours.*", cam=[2.3, 2.5, 0.22, 0.87], fx=["red"], sfx=["paper", "sting"],
             p=dict(tooth=0, tip=1, star=1, open=1)),
        dict(scene="toothpillow", say="Now I need yours.", voice="monster", cam=[1.5, 1.7, 0.7, 0.68], fx=["red", "shake"],
             p=dict(tooth=0, tip=1, star=1, open=1, peek=[0, 1])),
        dict(scene="toothpillow", text="Check under the bed... or call Mom?", cam=[1.3, 1.4, 0.4, 0.72], fx=["red"],
             p=dict(tooth=0, tip=1, star=1, open=1, peek=1, fingers=[0.55, 0.8], lift=0.3), hold=0.4),
    ])

# Top Bunk Part 1 (2026-12-17 02:30 UTC run; fresh Part 1 in the top-3 shape: a sibling's private goodnight ritual + the sibling AWAY
# (moved out to college; her GO OWLS pennant still taped to her rail in frame 1) + one household object (the bunk bed). Hook formula
# "other" (breaks timestamp / only-knows / dont-asleep-but). New noir scene `bunkbed` (bottom bunk looking up at her slats).
# Ritual: every night she knocks three times on her slats, you knock back twice. She left in August. At 1:40 three knocks; you knock
# back out of habit; the slats bow down in a long body shape; a grey arm hangs over the rail; an upside-down head: "Night, bug."
# Vote KNOCK / RUN. Loops to the hook framing.
BUNK = dict(
    slug="44-top-bunk", part=1, style="noir", title="Top Bunk", series="TOP BUNK, PART 1", amb="bedroom", amb_map=True, end=3.0,
    choice=(("KNOCK", "hand"), ("RUN", "run")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment one word. knock, or run. Follow so Part 2 lands in your feed.",
    shots=[
        dict(scene="bunkbed", hook="You knock back twice. But your sister moved out in August.", card="SHE MOVED OUT. IT KNOCKED.",
             cam=[1.3, 1.4, 0.45, 0.36], fx=["shake"], sfx=["slat3"], p=dict(knock=3, sag=0.7, hand=[0.75, 0.9])),
        dict(scene="bunkbed", text="Every night, your big sister knocks three times on her slats.", cam=[1.5, 1.65, 0.48, 0.2], sfx=["slat3"],
             p=dict(knock=3, warm=1, sis=1)),
        dict(scene="bunkbed", text="You knock back twice. Goodnight.", cam=[1.8, 1.95, 0.4, 0.4], sfx=["slat2"], p=dict(knock=2, warm=1, sis=[1, 0.6])),
        dict(scene="bunkbed", text="In August, she left for college.", cam=[2.1, 2.3, 0.7, 0.36], sfx=["cloth"], p=dict()),
        dict(scene="bunkbed", text="Her bunk's been empty ever since.", cam=[1.15, 1.25, 0.5, 0.3], p=dict()),
        dict(scene="bunkbed", text="At one forty... three knocks.", cam=[1.6, 1.75, 0.48, 0.22], sfx=["slat3"], p=dict(knock=3)),
        dict(scene="bunkbed", text="You knock back. Out of habit.", cam=[1.9, 2.05, 0.42, 0.42], sfx=["slat2"], p=dict(knock=2)),
        dict(scene="bunkbed", text="Then the slats bend... *down.*", cam=[1.5, 1.7, 0.5, 0.2], flash=True, fx=["shake"], sfx=["sting", "bunk_sag"],
             p=dict(sag=[0, 1])),
        dict(scene="bunkbed", text="Something long is lying up there.", cam=[1.25, 1.4, 0.5, 0.24], fx=["red"], sfx=["creak"], p=dict(sag=1)),
        dict(scene="bunkbed", text="A grey arm slides over the rail.", cam=[1.6, 1.8, 0.38, 0.45], sfx=["cloth"], p=dict(sag=1, hand=[0, 1])),
        dict(scene="bunkbed", text="Then her face... upside down.", cam=[1.7, 1.9, 0.5, 0.42], fx=["red"], p=dict(sag=1, hand=1, peek=[0, 1])),
        dict(scene="bunkbed", say="Night, bug.", voice="sister", cam=[2.0, 2.2, 0.5, 0.45], fx=["red", "shake"], p=dict(sag=1, hand=1, peek=1)),
        dict(scene="bunkbed", text="Knock again... or run for the door?", cam=[1.3, 1.36, 0.45, 0.36], fx=["red"],
             p=dict(sag=1, hand=[0.9, 0.75], peek=[1, 0], knock=3), hold=0.4),
    ])

# Door Gap Part 1 (2026-12-17 05:30 UTC run; fresh Part 1 in the top-3 shape: a little BROTHER's private goodnight signal + the brother
# AWAY (sleeping over at Grandma's; his sticky note "AT GRANDMA'S - MAX" on your door in frame 1) + one household object (his
# flashlight). Family member other than Mom (hookvariety: Mom 3 of the last 5). Hook formula dont-other ("Don't flash back ... but").
# New noir scene `doorgap` (your closed door from your pillow; hall nightlight line under it; flashlight flashes, feet shadows, long
# fingers sliding across the boards, eyes in the gap) + sfx flick2/flick4/myflick2/floor_tap4/nail_scrape + voice kind `brother`.
# Ritual: every night he flashes his flashlight under your door twice (you awake?), you flash back twice. Tonight he's at Grandma's.
# At 1:50 two flashes; you don't answer; two more; then long fingers slide under the door and tap: two... and two. His voice from the
# gap: "You awake?" Vote FLASH BACK / STAY DARK. Loops to the hook framing.
DOORGAP = dict(
    slug="45-door-gap", part=1, style="noir", title="Door Gap", series="DOOR GAP, PART 1", amb="bedroom", amb_map=True, end=3.0,
    choice=(("FLASH BACK", "bulb"), ("STAY DARK", "sleep")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment one word. flash, or dark. Follow so Part 2 lands in your feed.",
    shots=[
        dict(scene="doorgap", hook="Don't flash back. Your brother's at Grandma's, but it's flashing.", card="HE'S AWAY. IT'S FLASHING.",
             cam=[1.3, 1.4, 0.5, 0.5], fx=["shake"], sfx=["flick2"], p=dict(blink=2, torch=0.8, feet=1, clock=1)),
        dict(scene="doorgap", text="Every night, your little brother flashes a light under your door.", cam=[1.5, 1.65, 0.5, 0.7], sfx=["flick2"],
             p=dict(blink=2, feet=1)),
        dict(scene="doorgap", text="Two flashes means... you awake?", cam=[1.9, 2.1, 0.5, 0.74], sfx=["flick2"], p=dict(blink=2, feet=1)),
        dict(scene="doorgap", text="You flash back twice. Goodnight.", cam=[1.4, 1.55, 0.62, 0.8], sfx=["myflick2"], p=dict(beam=2, hold=1)),
        dict(scene="doorgap", text="Tonight he's at Grandma's.", cam=[2.2, 2.4, 0.5, 0.57], sfx=["paper"], p=dict()),
        dict(scene="doorgap", text="At one fifty... two flashes.", cam=[1.6, 1.75, 0.5, 0.72], sfx=["flick2"], p=dict(blink=2, clock=1)),
        dict(scene="doorgap", text="You don't move.", cam=[1.8, 1.95, 0.82, 0.92], p=dict(hold=1, clock=1)),
        dict(scene="doorgap", text="Two more. *Faster.*", cam=[1.7, 1.85, 0.5, 0.73], sfx=["flick4"], p=dict(blink=4, feet=1, clock=1)),
        dict(scene="doorgap", text="Then... fingers slide under the door. *Long ones.*", cam=[1.5, 1.7, 0.5, 0.78], flash=True, fx=["shake"], sfx=["sting", "nail_scrape"],
             p=dict(dark=1, fingers=[0, 1], clock=1)),
        dict(scene="doorgap", text="They tap the floor. Two... and two.", cam=[1.9, 2.1, 0.5, 0.8], fx=["red"], sfx=["floor_tap4"], p=dict(dark=1, fingers=1, tap=4)),
        dict(scene="doorgap", text="From the gap... his voice.", cam=[2.1, 2.3, 0.5, 0.74], p=dict(dark=1, fingers=1, peek=[0, 1])),
        dict(scene="doorgap", say="You awake?", voice="brother", cam=[2.4, 2.6, 0.5, 0.74], fx=["red", "shake"], p=dict(dark=1, fingers=1, peek=1)),
        dict(scene="doorgap", text="Flash back... or stay dark?", cam=[1.3, 1.36, 0.5, 0.5], fx=["red"],
             p=dict(blink=2, torch=0.8, feet=1, clock=1, fingers=[1, 0], peek=[1, 0]), hold=0.4),
    ])

# Longest Night Part 1 (2026-12-18 07:29 UTC run: trimmed 12->10 shots, 88->~68 words, flash moved before the "Mom's right here" reveal
# so the peak lands ~57% (lint said 78%); dropped the hook-repeat "It's nine forty" line (camera-carry 4->5).)
# (2026-12-17 06:30 UTC run: PREPPED (score, stills, voice check); render when the backlog drops below 2, post
# Dec 20-21 for the winter solstice). Top-3 shape: you + Mom's private ritual (one candle kept lit through the longest night until the
# stove clock says 7:21 and the sun comes back), Mom asleep IN frame 1 at the table, the impossibility in frame 1 (big green 9:40 AM
# on the stove clock, black yard). Something else knows the ritual: Mom's voice from the window says the blow-out line while Mom is
# asleep right here. Hook formula only-knows ("Only you and Mom ..."; hookscore 82.3 STRONG). Scene `solstice` + sfx frost_spread /
# candle_gutter. Vote KEEP IT LIT / WAKE MOM. Loops to the hook framing. Never reuse the Candle Reel's moving-candle beat.
SOLSTICE = dict(
    slug="46-longest-night", part=1, style="noir", title="Longest Night", series="LONGEST NIGHT, PART 1", amb="winterwin", amb_map=True, end=3.0,
    choice=(("KEEP IT LIT", "bulb"), ("WAKE MOM", "hand")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment one word. lit, or wake. Follow so Part 2 lands in your feed.",
    shots=[
        dict(scene="solstice", hook="Only you and Mom keep this candle lit. It's 9:40 AM, still dark.", card="9:40 AM. STILL NO SUN.",
             cam=[1.3, 1.4, 0.62, 0.62], keep=(612, 922, 884, 1018), fx=["shake"], sfx=["candle_gutter"], p=dict(clock="9:40", eyes=0.6)),
        dict(scene="solstice", text="At seven twenty-one, sunrise. Then you blow it out.", cam=[1.6, 1.8, 0.7, 0.68], keep=(612, 922, 884, 1018), p=dict(clock="7:21", dawn=1)),
        dict(scene="solstice", text="Tonight Mom fell asleep at four.", cam=[1.9, 2.05, 0.3, 0.85], sfx=["cloth"], p=dict(clock="4:02")),
        dict(scene="solstice", text="At nine forty, from the window... Mom's voice.", cam=[1.7, 1.9, 0.48, 0.5], fx=["red"], p=dict(clock="9:40", eyes=1)),
        dict(scene="solstice", say="Blow it out, baby. It's morning.", voice="mom", cam=[1.9, 2.1, 0.48, 0.55], fx=["red"], p=dict(clock="9:40", eyes=1)),
        dict(scene="solstice", text="Then... something tall, at the window.", cam=[1.4, 1.6, 0.45, 0.4], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(clock="9:40", near=[0.2, 1], candle=0.8)),
        dict(scene="solstice", text="But Mom's right here. *Asleep.*", cam=[2.0, 2.2, 0.3, 0.86], p=dict(clock="9:40", eyes=1)),
        dict(scene="solstice", text="A grey hand presses flat. Frost spreads.", cam=[1.8, 2.0, 0.36, 0.5], fx=["red"], sfx=["frost_spread"],
             p=dict(clock="9:40", near=1, hand=[0, 1], candle=0.8)),
        dict(scene="solstice", text="The flame leans toward the glass.", cam=[1.8, 2.0, 0.5, 0.88], sfx=["candle_gutter"], p=dict(clock="9:40", eyes=1, candle=0.75)),
        dict(scene="solstice", text="Keep it lit... or wake Mom?", cam=[1.3, 1.36, 0.62, 0.62], keep=(612, 922, 884, 1018), fx=["red"],
             p=dict(clock="9:40", near=[1, 0], hand=[1, 0], eyes=0.6, candle=0.9), hold=0.4),
    ])

ODK4 = dict(
    slug="37-only-dad-knows-stocking", style="noir", title="Only Dad Knows #3", series="ONLY DAD KNOWS #3", amb="house", end=3.0,
    choice=(("OPEN IT", "gift"), ("HIDE IT", "hide")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment one word. open it, or hide it. Follow so Part 2 lands in your feed.",
    shots=[
        dict(scene="mantel", hook="Only Dad hangs the stockings. Tonight there's one too many.", card="FOUR OF US. FIVE STOCKINGS.",
             cam=[1.25, 1.45, 0.44, 0.48], fx=["shake"], sfx=["sting"], p=dict(s5=1, wig=0.6, tag=1, hall_eyes=1)),
        dict(scene="mantel", text="Four, one for each of you. He counts them out loud every *night.*", cam=[1.0, 1.1, 0.47, 0.5], p=dict(count=[0, 4.2])),
        dict(scene="mantel", text="Tonight you hear it from the hall. One, two, three, four...", cam=[1.1, 1.25, 0.3, 0.42], sfx=["creak"], p=dict(count=[0, 4.2])),
        dict(scene="mantel", say="Five.", cam=[1.35, 1.6, 0.6, 0.48], flash=True, fx=["shake"], sfx=["sting"], p=dict(count=5, s5=[0, 1])),
        dict(scene="mantel", text="A fifth stocking. Your name, stitched in Dad's *handwriting.*", cam=[1.5, 1.7, 0.7, 0.46], p=dict(s5=1, tag=[0, 1])),
        dict(scene="mantel", text="But your stocking is already *there.*", cam=[1.5, 1.7, 0.36, 0.46], p=dict(s5=1, tag=1)),
        dict(scene="mantel", text="Then the new one... *moves.*", cam=[1.6, 1.85, 0.72, 0.5], fx=["shake"], sfx=["sting"], p=dict(s5=1, tag=1, wig=[0, 1])),
        dict(scene="mantel", text="Dad's been asleep upstairs since *ten.*", cam=[1.35, 1.55, 0.15, 0.31], fx=["red"], sfx=["snore"], p=dict(s5=1, tag=1, wig=0.6, hall_eyes=[0, 1])),
        dict(scene="mantel", text="Open it... or *hide it?*", cam=[1.25, 1.45, 0.44, 0.48], fx=["red"], p=dict(s5=1, wig=0.6, tag=1, hall_eyes=1), hold=0.4),
    ])

# Three Pats Part 1 (2026-12-17 11:30 UTC run: PREPPED (score, stills, voice check); render when the backlog drops below 2). Top-3
# shape with a family member other than Mom: DAD's private ritual + Dad AWAY (he drives the town snowplow on storm nights; his orange
# beacon sweeping the room + his plow passing the window = the away-proof, visible in frame 1). Hook formula "other" (best IG hold,
# 56.7 %; breaks the only-knows streak). New noir scene `plowtuck` (down the bed at your feet, footboard, street window, hall door) +
# sfx pat3 / plow_pass. Ritual: before every storm shift Dad tucks you in tight and pats your foot three times: back soon. At 2:30
# the quilt pulls tight, three pats; then his plow drives past outside; FLASH: something tall bent over the bed; grey fingers slide up
# the quilt; in Dad's voice: "Back soon, buddy." Vote KICK IT OFF / STAY TUCKED. Loops to the hook framing.
PLOW = dict(
    slug="47-three-pats", part=1, style="noir", title="Three Pats", series="THREE PATS, PART 1", amb="winterwin", amb_map=True, end=3.0,
    choice=(("KICK IT OFF", "run"), ("STAY TUCKED", "sleep")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment one word. kick, or stay. Follow so Part 2 lands in your feed.",
    shots=[
        dict(scene="plowtuck", hook="You got Dad's three pats. But he's out plowing the roads.", card="HE'S OUT PLOWING. IT PATTED.",
             cam=[1.3, 1.4, 0.5, 0.6], fx=["shake"], sfx=["pat3"], p=dict(hand=1, grey=1, pat=3, tight=0.6, beacon=1, clock=1)),
        dict(scene="plowtuck", text="On storm nights, Dad drives the snowplow till sunrise.", cam=[1.5, 1.65, 0.26, 0.46], sfx=["zip"],
             p=dict(warm=1, dad=1)),
        dict(scene="plowtuck", text="Before he goes, he tucks you in tight.", cam=[1.6, 1.8, 0.5, 0.64], sfx=["cloth"], p=dict(warm=1, hand=1, grey=0, tight=[0, 0.5])),
        dict(scene="plowtuck", text="Three pats on your foot... means back soon.", cam=[1.9, 2.05, 0.5, 0.64], sfx=["pat3"], p=dict(warm=1, hand=1, grey=0, pat=3, tight=0.5)),
        dict(scene="plowtuck", text="Tonight he left at ten.", cam=[1.7, 1.85, 0.75, 0.4], sfx=["plow_pass"], p=dict(plow=[0.1, 0.75], beacon=1)),
        dict(scene="plowtuck", text="At two thirty... the quilt pulls tight.", cam=[1.5, 1.7, 0.42, 0.66], sfx=["cloth"], p=dict(clock=1, tight=[0, 1])),
        dict(scene="plowtuck", text="Pat. Pat. *Pat.*", cam=[2.0, 2.2, 0.5, 0.64], sfx=["pat3"], p=dict(hand=[0, 1], grey=1, pat=3, tight=1)),
        dict(scene="plowtuck", text="Then Dad's plow drives past... outside.", cam=[1.4, 1.55, 0.62, 0.5], sfx=["plow_pass"], p=dict(plow=[0.1, 0.75], beacon=1, hand=1, grey=1, tight=1)),
        dict(scene="plowtuck", text="So who... is bent over your bed?", cam=[1.3, 1.5, 0.56, 0.42], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(near=[0, 1], hand=1, grey=1, tight=1)),
        dict(scene="plowtuck", text="Grey fingers slide up the quilt.", cam=[1.5, 1.7, 0.5, 0.75], fx=["red"], sfx=["cloth"], p=dict(near=1, hand=1, grey=1, tight=1, creep=[0, 1])),
        dict(scene="plowtuck", say="Back soon, buddy.", voice="dad", cam=[1.8, 2.0, 0.5, 0.74], fx=["red", "shake"], p=dict(near=1, hand=1, grey=1, tight=1, creep=1)),
        dict(scene="plowtuck", text="Kick it off... or stay tucked?", cam=[1.3, 1.36, 0.5, 0.6], fx=["red"],
             p=dict(hand=1, grey=1, pat=3, tight=0.6, beacon=1, clock=1, near=[1, 0]), hold=0.4),
    ])

# 48 Santa's Note, Part 1 (prepped 2026-12-17 15:30 UTC; post Dec 23 evening UTC or Dec 24). Mom's Christmas Eve ritual: she
# writes Santa's thank-you note herself in loopy handwriting and signs it with a tiny reindeer. Tonight she fell asleep on the couch;
# at 2:30 a pen scratches at the coffee table, in her handwriting, while she snores; the cookie bite has too many teeth; the last
# line: "See you upstairs." FLASH: something folded up inside the fireplace (new _hh_thing silhouette) leans out. Hook formula
# dont-asleep-but (hookscore 92.6). Vote WAKE MOM / RUN UPSTAIRS. Loops to the hook framing.
SANTA_LINES = ["Thank you for", "the cookies!", "Love, Santa"]
SANTA_LAST = ["Thank you for", "staying up.", "See you upstairs."]
SANTA = dict(
    slug="48-santas-note", part=1, style="noir", title="Santa's Note", series="SANTA'S NOTE, PART 1", amb="fire", amb_map=True, end=3.0,
    pron={"santa's": "sˈæntəz"},
    choice=(("WAKE MOM", "wake"), ("RUN UPSTAIRS", "run")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment one word. wake, or run. Follow so Part 2 lands in your feed.",
    shots=[
        dict(scene="hearth", hook="Don't read Santa's note. Mom's asleep, but the pen is moving.", card="MOM'S ASLEEP. THE PEN ISN'T.",
             cam=[1.6, 1.7, 0.56, 0.8], fx=["shake"], sfx=["pen_scratch"], p=dict(mom=1, pen=1, writing=1, note=0.6, lines=SANTA_LAST, embers=0.8)),
        dict(scene="hearth", text="Every Christmas Eve, Mom writes Santa's note herself.", cam=[1.0, 1.1, 0.5, 0.5],
             p=dict(view="note", note=[0, 1], lines=SANTA_LINES)),
        dict(scene="hearth", text="At two thirty, a pen starts scratching.", cam=[1.0, 1.15, 0.5, 0.6], sfx=["pen_scratch"],
             p=dict(mom=1, pen=1, writing=1, note=0.2, lines=SANTA_LAST, embers=0.6)),
        dict(scene="hearth", text="It's her handwriting.", cam=[1.25, 1.4, 0.5, 0.5], sfx=["pen_scratch"],
             p=dict(view="note", pen=1, writing=1, note=[0.1, 0.45], lines=SANTA_LAST)),
        dict(scene="hearth", text="But Mom is still snoring.", cam=[1.6, 1.75, 0.68, 0.62], sfx=["snore"], p=dict(mom=1, embers=0.6, note=0.45, lines=SANTA_LAST)),
        dict(scene="hearth", text="Then the last line...", cam=[1.4, 1.55, 0.5, 0.48], sfx=["pen_scratch"],
             p=dict(view="note", pen=1, writing=1, note=[0.5, 0.75], lines=SANTA_LAST, bite=1)),
        dict(scene="hearth", text="See you *upstairs.*", cam=[1.3, 1.5, 0.35, 0.68], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(mom=1, figure=1, feyes=[0, 1], unfold=[0, 0.4], embers=0.6, note=1, lines=SANTA_LAST, sign=1)),
        dict(scene="hearth", text="The cookie bite has far too many teeth.", cam=[1.3, 1.45, 0.5, 0.82], sfx=["cloth"],
             p=dict(view="note", bite=1, note=0.5, lines=SANTA_LAST)),
        dict(scene="hearth", text="Something in the fireplace... is reaching for you.", cam=[1.4, 1.6, 0.4, 0.74], fx=["red"], sfx=["cloth"],
             p=dict(mom=1, figure=1, feyes=1, unfold=[0.4, 1], embers=0.6, note=1, lines=SANTA_LAST, sign=1)),
        dict(scene="hearth", text="Wake Mom... or run upstairs?", cam=[1.6, 1.66, 0.56, 0.8], fx=["red"],
             p=dict(mom=1, pen=1, writing=1, note=0.6, lines=SANTA_LAST, embers=0.8, figure=1, feyes=1, unfold=[1, 0]), hold=0.4),
    ])

# 49 Flag's Up, Part 1 (2026-12-17 16:30 UTC; new location: Grandpa's ice-fishing shanty, new noir scene `shanty`). Grandpa's ritual:
# overnight ice fishing every winter; when the little bell on the rod jingles he whispers "flag's up, kiddo" and lets you reel it in.
# Tonight he's snoring on the cot; at 1:15 the bell jingles and HIS line comes from the hole. FLASH: a long grey arm comes up out of the
# water and lays its hand on the floor by your boot, taps twice. Hook formula only-knows (hookscore 80.0). Vote REEL IT IN / WAKE GRANDPA.
FLAG = dict(
    slug="49-flags-up", part=1, style="noir", title="Flag's Up", series="FLAG'S UP, PART 1", amb="ice", amb_map=True, end=3.0,
    choice=(("REEL IT IN", "hand"), ("WAKE GRANDPA", "eye")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment one word. reel, or wake. Follow so Part 2 lands in your feed.",
    shots=[
        dict(scene="shanty", hook="Only your grandpa says flag's up. You just heard it. He's snoring.", card="HE'S SNORING. WHO SAID IT?",
             cam=[1.3, 1.4, 0.5, 0.72], fx=["shake"], sfx=["tipbell"], p=dict(gpa=1, bell=1, rise=1, eyes=0.6)),
        dict(scene="shanty", text="Every winter, Grandpa takes you ice fishing overnight.", cam=[1.45, 1.6, 0.52, 0.24],
             p=dict(gpa=1)),
        dict(scene="shanty", text="When the rod bell jingles, he whispers... flag's up, kiddo.", cam=[1.8, 2.0, 0.62, 0.68], sfx=["tipbell"],
             p=dict(gpa=1, bell=[1, 0.2])),
        dict(scene="shanty", text="Then you reel it in.", cam=[1.5, 1.62, 0.6, 0.8], sfx=["line_pull"], p=dict(gpa=1, tight=[0, 0.6], ripple=0.6)),
        dict(scene="shanty", text="Tonight he fell asleep at nine.", cam=[1.7, 1.85, 0.3, 0.6], sfx=["snore"], p=dict(gpa=1)),
        dict(scene="shanty", text="At one fifteen... the bell jingles.", cam=[1.8, 2.0, 0.64, 0.66], sfx=["tipbell"], p=dict(gpa=1, bell=1)),
        dict(scene="shanty", say="Flag's up, kiddo.", voice="dad", cam=[1.6, 1.75, 0.58, 0.8], p=dict(gpa=1, bell=0.3, eyes=[0, 0.5])),
        dict(scene="shanty", text="Grandpa is still snoring.", cam=[1.7, 1.85, 0.3, 0.6], sfx=["snore"], p=dict(gpa=1, eyes=0.3)),
        dict(scene="shanty", text="The line goes tight.", cam=[1.5, 1.7, 0.62, 0.72], sfx=["line_pull"],
             p=dict(gpa=1, tight=[0, 1], bell=0.5)),
        dict(scene="shanty", text="Then a grey hand... comes out of the *hole.*", cam=[1.3, 1.5, 0.55, 0.8], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(gpa=1, tight=1, rise=[0, 1], eyes=[0, 1])),
        dict(scene="shanty", text="It taps the floor by your boot.", cam=[1.6, 1.8, 0.5, 0.86], fx=["red"], sfx=["tap_ice"],
             p=dict(gpa=1, tight=1, rise=1, tap=2, eyes=1)),
        dict(scene="shanty", text="Reel it in... or wake up Grandpa?", cam=[1.3, 1.36, 0.5, 0.72], fx=["red"],
             p=dict(gpa=1, bell=1, rise=1, eyes=0.6), hold=0.4),
    ])

# 50 Locked Up Tight, Part 1 (2026-12-17 19:30 UTC; new location: the living room at night seen from the couch, new noir scene `lockup`).
# Mom's ritual: every night she checks our locks, rattles each door twice and whispers "locked up tight". Tonight she fell asleep on
# the couch next to you; at 1:40 the back door rattles twice, her voice says it... her lips never move. Then the front door, then
# the deadbolt turns. FLASH: a tall grey thing at the front door - it isn't keeping anything out, it's locking you IN; it turns to
# check on you. Hook formula only-knows (hookscore 83.0). Vote SHAKE MOM / STAY STILL. Mom asleep IN frame 1 (top-3 shape).
LOCKUP = dict(
    slug="50-locked-up-tight", part=1, style="noir", title="Locked Up Tight", series="LOCKED UP TIGHT, PART 1", amb="house", amb_map=True, end=3.0,
    choice=(("SHAKE MOM", "hand"), ("STAY STILL", "eye")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment one word. shake, or still. Follow so Part 2 lands in your feed.",
    shots=[
        dict(scene="lockup", hook="Only Mom checks our locks. She's asleep beside you. They're rattling.", card="MOM'S ASLEEP. WHO'S LOCKING UP?",
             cam=[1.3, 1.33, 0.64, 0.58], fx=["shake"], sfx=["knob_rattle2"], p=dict(mom=1, hand=1, rattle=1)),
        dict(scene="lockup", text="Every night before bed,", cam=[1.15, 1.3, 0.5, 0.5], p=dict(mom=0)),
        dict(scene="lockup", text="she rattles each door twice... and whispers, locked up tight.", cam=[1.8, 2.0, 0.8, 0.53], sfx=["knob_rattle2"],
             p=dict(rattle=1)),
        dict(scene="lockup", text="Tonight she's asleep beside you.", cam=[1.7, 1.85, 0.74, 0.69], sfx=["cloth"], p=dict(mom=1)),
        dict(scene="lockup", text="At one forty, the back door rattles. Twice.", cam=[1.9, 2.1, 0.52, 0.45], sfx=["knob_rattle2"],
             p=dict(mom=1, rattle_back=1)),
        dict(scene="lockup", say="Locked up tight.", voice="mom", cam=[2.0, 2.2, 0.52, 0.43], p=dict(mom=1, hallfig=[0, 0.8])),
        dict(scene="lockup", text="Mom's lips didn't move.", cam=[2.2, 2.4, 0.8, 0.71], p=dict(mom=1)),
        dict(scene="lockup", text="Then the front door. Twice.", cam=[1.7, 1.85, 0.8, 0.54], sfx=["knob_rattle2"], p=dict(mom=1, rattle=1, hand=1)),
        dict(scene="lockup", text="The deadbolt turns...", cam=[2.0, 2.2, 0.82, 0.51], sfx=["lock"], p=dict(mom=1, hand=1, bolt=[0, 1])),
        dict(scene="lockup", text="It isn't keeping something out. It's locking you *in.*", cam=[1.3, 1.5, 0.62, 0.45], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(mom=1, figure=1, eyes=[0, 1], bolt=1)),
        dict(scene="lockup", text="Now it's checking on *you.*", cam=[1.5, 1.7, 0.62, 0.42], fx=["red"], sfx=["creak"],
             p=dict(mom=1, figure=1, look=[0, 1], eyes=1, bolt=1)),
        dict(scene="lockup", text="Shake Mom awake... or stay still?", cam=[1.3, 1.33, 0.64, 0.58], fx=["red"],
             p=dict(mom=1, figure=1, look=1, eyes=0.7, bolt=1), hold=0.4),
    ])

# 51 Hearing Aids, Part 1 (2026-12-17 21:45 UTC; new location: Grandma's guest room seen from the pillow, new noir scene `guestroom`).
# Ritual: at Grandma's, when you can't sleep you whisper through the wall and she knocks back once, "I'm here, sweetheart."
# Tonight she left her hearing aids in a glass by YOUR bed (she can't hear a thing without them). 3:12, you whisper anyway: one
# knock... "I'm here, sweetheart." Not from the wall: from under your bed. FLASH: a long grey hand comes up and takes her hearing
# aids. Hook formula timestamp (hookscore 93.8; rotates off only-knows). Vote SCREAM FOR HER / STAY QUIET. Loops to the glass.
AIDS = dict(
    slug="51-hearing-aids", part=1, style="noir", title="Hearing Aids", series="HEARING AIDS, PART 1", amb="house", amb_map=True, end=3.0,
    choice=(("SCREAM", "mouth"), ("STAY QUIET", "eye")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment one word. scream, or quiet. Follow so Part 2 lands in your feed.",
    shots=[
        dict(scene="guestroom", hook="At 3:12, Grandma can't hear without these. So who answered you?", card="GRANDMA CAN'T HEAR. WHO ANSWERED?",
             cam=[1.35, 1.42, 0.66, 0.6], fx=["shake"], sfx=["knock_under"], keep=(560, 740, 760, 1020), p=dict(reach=[0.25, 0.4], under=1)),
        dict(scene="guestroom", text="At Grandma's, when you can't sleep,", cam=[1.1, 1.25, 0.5, 0.45], p=dict()),
        dict(scene="guestroom", text="you whisper through the wall... and she knocks back once.", cam=[1.8, 2.0, 0.56, 0.48], sfx=["knock_wall"], p=dict(knock=1)),
        dict(scene="guestroom", say="I'm here, sweetheart.", voice="grandma", cam=[1.6, 1.75, 0.52, 0.46], p=dict()),
        dict(scene="guestroom", text="Tonight her hearing aids sit by your bed.", cam=[2.0, 2.25, 0.75, 0.58], sfx=["cloth"], p=dict()),
        dict(scene="guestroom", text="Three twelve. You whisper anyway.", cam=[1.8, 2.0, 0.33, 0.27], sfx=["tick"], keep=(220, 320, 380, 480), p=dict()),
        dict(scene="guestroom", text="One knock.", cam=[1.6, 1.8, 0.62, 0.86], fx=["shake"], sfx=["knock_under"], p=dict(under=1)),
        dict(scene="guestroom", say="I'm here, sweetheart.", voice="grandma", cam=[1.8, 2.0, 0.63, 0.88], p=dict(eyes=[0, 0.5])),
        dict(scene="guestroom", text="Not from the wall... from under your bed.", cam=[1.5, 1.65, 0.62, 0.8], p=dict(eyes=[0.5, 1])),
        dict(scene="guestroom", text="It reaches up... and takes them.", cam=[1.3, 1.5, 0.66, 0.6], flash=True, fx=["shake"], sfx=["sting", "aid_take"],
             p=dict(reach=[0.3, 1], take=[0, 1])),
        dict(scene="guestroom", text="Now she can't hear you *scream.*", cam=[1.6, 1.8, 0.66, 0.6], fx=["red"], sfx=["creak"], p=dict(reach=1, take=1)),
        dict(scene="guestroom", text="Scream for Grandma... or stay quiet?", cam=[1.35, 1.38, 0.66, 0.6], fx=["red"],
             p=dict(reach=[0.4, 0.3], under=0), hold=0.4),
    ])

# 52 Only Dad Knows #3, Part 2 (2026-12-17 22:45 UTC run). ODK3 stocking reached 357 IG views = 2.3x the median of the last 10
# (152) -> due Part 2. Vote: HIDE IT 1 (OPEN IT 0; write-ins BURN IT 1, IRISH JIG 1). You shove the fifth stocking in the hall
# closet and lean on the door; the light under it breathes; a gift tag slides out in Dad's handwriting: HIDE BETTER. Back in the
# living room, five stockings again, the new one bulging and twitching; Dad snoring upstairs, but eyes in the dark hall, and Dad's
# voice: "Hide it again, kiddo." Vote HIDE AGAIN / WAKE DAD. Reuses mantel + giftcloset (Part 2 = same house). Loops to the mantel.
# 2026-12-17 23:40: the hook and the "Five." beat cropped the left stocking, so the frame showed FOUR while the narrator said
# "five". MANTEL5 = all five stockings (cuffs to toes, sway room) kept in frame on those shots and the loop shot.
MANTEL5 = (160, 640, 760, 930)
ODK4P2 = dict(
    slug="37-only-dad-knows-stocking", part=2, style="noir", title="Only Dad Knows #3, Part 2", series="ONLY DAD KNOWS #3, PART 2", amb="house", end=3.0,
    choice=(("HIDE AGAIN", "hide"), ("WAKE DAD", "eye")), ask_foot="THE WINNER DECIDES PART 3",
    outro="Comment one word. hide, or wake. Follow so Part 3 lands in your feed.",
    shots=[
        dict(scene="mantel", hook="Don't hide it again. Dad's asleep, but the stocking came back.", card="YOU HID IT. IT CAME BACK.",
             cam=[1.3, 1.42, 0.5, 0.48], keep=MANTEL5, fx=["shake"], sfx=["sting"], p=dict(s5=1, wig=0.7, tag=1, hall_eyes=0.6)),
        dict(scene="giftcloset", text="You voted hide it. So you shoved it in the hall closet,", cam=[1.05, 1.18, 0.5, 0.62], sfx=["door_close"], p=dict(open=[0.4, 0], tree=0.6)),
        dict(scene="giftcloset", text="and leaned on the door... *hard.*", cam=[1.15, 1.28, 0.5, 0.66], sfx=["creak"], p=dict(tree=0.6)),
        dict(scene="giftcloset", text="Then the light under it started to *breathe.*", cam=[1.3, 1.45, 0.5, 0.74], p=dict(hum=1, tree=0.6)),
        dict(scene="giftcloset", text="A tag slid out. Dad's handwriting.", cam=[1.7, 1.9, 0.5, 0.86], sfx=["paper"], p=dict(hum=0.6, tag=[0, 1], tag_text="hide better", tree=0.6)),
        dict(scene="giftcloset", text="Hide better.", cam=[2.1, 2.3, 0.5, 0.88], fx=["red"], p=dict(hum=0.6, tag=1, tag_text="hide better", tree=0.6)),
        dict(scene="mantel", text="You ran back to the fireplace. One, two, three, four...", cam=[1.05, 1.15, 0.47, 0.5], sfx=["steps"], p=dict(count=[0, 4.2])),
        dict(scene="mantel", say="Five.", cam=[1.3, 1.42, 0.5, 0.48], keep=MANTEL5, flash=True, fx=["shake"], sfx=["sting"], p=dict(count=5, s5=1, tag=1, wig=[0, 1])),
        dict(scene="mantel", text="It's full now. Something's curled up *inside.*", cam=[1.7, 1.9, 0.72, 0.5], sfx=["cloth"], p=dict(count=5, s5=1, tag=1, wig=1)),
        dict(scene="mantel", text="Dad's still snoring upstairs... so who's in the *hall?*", cam=[1.4, 1.6, 0.15, 0.36], fx=["red"], sfx=["snore"], p=dict(s5=1, tag=1, wig=0.6, hall_eyes=[0, 1])),
        dict(scene="mantel", say="Hide it again, kiddo.", voice="dad", cam=[1.6, 1.8, 0.12, 0.38], fx=["red", "shake"], p=dict(s5=1, tag=1, wig=0.6, hall_eyes=1)),
        dict(scene="mantel", text="Hide it again... or wake Dad?", cam=[1.3, 1.36, 0.5, 0.48], keep=MANTEL5, fx=["red"], p=dict(s5=1, wig=0.7, tag=1, hall_eyes=[1, 0.6]), hold=0.4),
    ])

# 52 Snow Angels, Part 1 (2026-12-18 01:50 UTC; spin-off in the ODK3 shape per the 2x rule: Dad's holiday ritual + one too many).
# New location: the back yard through a frosted sliding glass door, behind Dad asleep in his recliner (new noir scene `angelyard`).
# Ritual: every first snow, you and Dad make two snow angels (his big one, your little one), then cocoa, and he falls asleep in his
# chair by the back door. Tonight there's a third angel by the fence: taller than Dad's, no footprints to it. Then the snow right
# outside the glass moves... FLASH: a fourth angel, something grey still lying in it, arms still sweeping. Hook formula dont-asleep-but
# (hookscore 83.0, 2 sentences; alternates only-knows 80.8 / 78.0). Vote WAKE DAD / SHUT THE BLINDS. Loops to the yard + Dad.
AY_KEEP = (150, 670, 760, 1330)   # Dad's head + the third angel together
ANGELS = dict(
    slug="52-snow-angels", part=1, style="noir", title="Snow Angels", series="SNOW ANGELS, PART 1", amb="winterwin", amb_map=True, end=3.0,
    choice=(("WAKE DAD", "wake"), ("SHUT THE BLINDS", "hide")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment wake, or blinds. Follow for Part 2.",
    shots=[
        dict(scene="angelyard", hook="Don't look at the yard. Dad's asleep, but there's a third snow angel.", card="TWO SNOW ANGELS. NOW THREE.",
             cam=[1.3, 1.38, 0.4, 0.66], keep=AY_KEEP, sfx=["snore"], p=dict(third=1)),
        dict(scene="angelyard", text="Every first snow, Dad and I make two snow angels.", cam=[1.1, 1.22, 0.46, 0.6], sfx=["steps_snow"], p=dict()),
        # 2026-12-18 06:45: cut "His big one... my little one." + "Then he falls asleep by the door." (Dad asleep is already in the hook) -> peak 75% -> earlier
        dict(scene="angelyard", text="Tonight there's a third, by the fence.", cam=[1.6, 1.8, 0.68, 0.5], sfx=["tick"], p=dict(third=1)),
        dict(scene="angelyard", text="Taller than Dad's. No footprints to it.", cam=[1.25, 1.4, 0.55, 0.6], p=dict(third=1)),
        dict(scene="angelyard", text="Then the snow by the glass... moves.", cam=[1.5, 1.65, 0.49, 0.71], sfx=["snow_swish"],
             p=dict(third=1, stir=[0, 1], fourth=[0, 0.35])),
        dict(scene="angelyard", text="A fourth angel... something's still lying in it.", cam=[1.3, 1.5, 0.49, 0.7], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(third=1, fourth=1, lying=[0.3, 1], eyes=1, sweep=0.6)),
        dict(scene="angelyard", text="Its arms are still *sweeping.*", cam=[1.7, 1.9, 0.49, 0.71], fx=["red"], sfx=["snow_swish"],
             p=dict(third=1, fourth=1, lying=1, eyes=1, sweep=1, sit=[0, 0.4])),
        dict(scene="angelyard", text="Wake Dad... or shut the blinds?", cam=[1.3, 1.34, 0.4, 0.66], keep=AY_KEEP, fx=["red"], sfx=["snore"],
             p=dict(third=1, fourth=1, lying=1, eyes=1, sweep=0.4, sit=0.4), hold=0.4),
    ])

# 53 Three Squeezes, Part 1 (2026-12-18 04:50 UTC; fresh Part 1, sibling ritual = our best recent shape (Top Bunk 238 / 16 s).
# New location: your bedroom from your pillow across the arm's-length gap to your twin's bed (new noir scene `twinbeds`).
# Ritual: when one twin has a bad dream she reaches across the gap and squeezes three times = "I'm here". Tonight your twin is at
# Grandma's, her bed made flat. 2:10 a hand finds yours, three squeezes. FLASH (by ~64%): the long grey arm comes from UNDER her
# bed, eyes in the dark; then her flat quilt takes a breath. Hook formula dont-away (hookscore 85.6; alternates only-knows 83.0 /
# 79.4; hookvariety run of 1 OK). Vote PULL AWAY / SQUEEZE BACK. Loops to the hand + eyes.
TB_KEEP = (300, 1100, 780, 1290)   # your hand + the grip + the eyes under her bed
SQUEEZE = dict(
    slug="53-three-squeezes", part=1, style="noir", title="Three Squeezes", series="THREE SQUEEZES, PART 1", amb="bedroom", amb_map=True, end=3.0,
    choice=(("PULL AWAY", "run"), ("SQUEEZE BACK", "hand")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment pull, or squeeze. Follow for Part 2.",
    shots=[
        dict(scene="twinbeds", hook="Don't squeeze back. Your twin's away, but her hand found yours.", card="SHE'S AWAY. IT SQUEEZED.",
             cam=[1.3, 1.4, 0.46, 0.72], keep=TB_KEEP, sfx=["heart"], p=dict(reach=1, grip=1, sq=1, eyes=0.8)),
        dict(scene="twinbeds", text="My twin's bed is an arm from mine.", cam=[1.05, 1.15, 0.52, 0.56], p=dict()),
        dict(scene="twinbeds", text="Bad dream? Reach across. Three squeezes... I'm here.", cam=[1.6, 1.8, 0.4, 0.73], sfx=["cloth"], p=dict()),
        dict(scene="twinbeds", text="Tonight her bed's empty. She's at Grandma's.", cam=[1.7, 1.9, 0.78, 0.58], sfx=["tick"], p=dict()),
        dict(scene="twinbeds", text="Two ten. A hand finds mine.", cam=[2.1, 2.3, 0.42, 0.77], sfx=["cloth"], p=dict(reach=[0.55, 1], grip=[0, 1])),
        dict(scene="twinbeds", text="One... two... three.", cam=[2.85, 2.6, 0.43, 0.785], sfx=["heart"], p=dict(reach=1, grip=1, sq=1)),
        dict(scene="twinbeds", text="It's coming from under her bed...", cam=[1.2, 1.35, 0.6, 0.73], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(reach=1, grip=1, eyes=[0, 1])),
        dict(scene="twinbeds", text="and it's way too long to be hers.", cam=[1.5, 1.7, 0.62, 0.76], fx=["red"], sfx=["creak"], p=dict(reach=1, grip=1, eyes=1, sq=0.4)),
        dict(scene="twinbeds", text="Then her flat quilt takes a *breath.*", cam=[1.5, 1.7, 0.78, 0.6], fx=["red"], p=dict(reach=1, grip=1, eyes=1, lump=[0, 1])),
        dict(scene="twinbeds", text="Pull away... or squeeze back?", cam=[1.3, 1.34, 0.46, 0.72], keep=TB_KEEP, fx=["red"],
             p=dict(reach=1, grip=1, eyes=1, lump=0.6, pull=[0, 0.3]), hold=0.4),
    ])

# 53 Three Squeezes, Part 2 (2026-12-18 12:40 UTC). Part 1 hit 362 IG views / 14.2 s avg in 2 h = 2.4x the median of the last 10
# (151) -> due Part 2 as the next Reel. Vote: SQUEEZE BACK 2, PULL AWAY 0. You squeezed back three times; it went still, then
# squeezed back FOUR (the twins never do four); FLASH: her flat quilt sits up, draped, taller than Dad, leaning toward you (new
# twinbeds param `sit`); in your twin's voice: "Your turn. Come under."; then it pulls. Hook formula dont-away (hookscore 87.0
# STRONG; alternates 84.4 only-knows / 63.8 / 62.2 you-voted). Vote PULL FREE / SCREAM FOR MOM. Loops to the grip + eyes.
SQUEEZE2 = dict(
    slug="53-three-squeezes", part=2, style="noir", title="Three Squeezes, Part 2", series="THREE SQUEEZES, PART 2", amb="bedroom", amb_map=True, end=3.0,
    choice=(("PULL FREE", "run"), ("SCREAM", "eye")), ask_foot="THE WINNER DECIDES PART 3",
    outro="Comment pull, or scream. Follow for Part 3.",
    shots=[
        dict(scene="twinbeds", hook="Don't pull. Your twin's away, but it won't let go of you.", card="SHE'S AWAY. IT WON'T LET GO.",
             cam=[1.3, 1.4, 0.46, 0.72], keep=TB_KEEP, sfx=["heart"], p=dict(reach=1, grip=1, sq=0.6, eyes=0.8, pull=0.25)),
        dict(scene="twinbeds", text="You voted squeeze back. So I did. One... two... three.", cam=[2.3, 2.5, 0.42, 0.77], sfx=["heart"], p=dict(reach=1, grip=1, sq=1)),
        dict(scene="twinbeds", text="It went still. Like it was listening.", cam=[1.5, 1.65, 0.62, 0.74], p=dict(reach=1, grip=1, eyes=[0.3, 1])),
        dict(scene="twinbeds", text="Then it squeezed back... four times.", cam=[2.85, 2.6, 0.43, 0.785], sfx=["heart"], p=dict(reach=1, grip=1, sq=1, eyes=1)),
        dict(scene="twinbeds", text="We never do four.", cam=[2.9, 3.1, 0.405, 0.44], sfx=["tick"], p=dict(reach=1, grip=1, eyes=1)),
        dict(scene="twinbeds", text="Her quilt sat up...", cam=[1.15, 1.3, 0.66, 0.52], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(reach=1, grip=1, eyes=1, sit=[0, 1])),
        dict(scene="twinbeds", text="taller than Dad.", cam=[1.6, 1.8, 0.72, 0.42], fx=["red"], sfx=["creak"], p=dict(reach=1, grip=1, eyes=1, sit=1)),
        dict(scene="twinbeds", text="Then, in her voice...", cam=[1.05, 1.12, 0.52, 0.58], fx=["red"], p=dict(reach=1, grip=1, eyes=1, sit=1)),
        dict(scene="twinbeds", say="Your turn. Come under.", voice="sister", cam=[2.2, 2.4, 0.74, 0.4], fx=["red", "shake"], p=dict(reach=1, grip=1, eyes=1, sit=1)),
        dict(scene="twinbeds", text="And it *pulled.*", cam=[1.6, 1.8, 0.5, 0.74], fx=["red"], sfx=["cloth"], p=dict(reach=1, grip=1, eyes=1, sit=1, pull=[0, 1])),
        dict(scene="twinbeds", text="Pull free... or scream?", cam=[1.3, 1.34, 0.46, 0.72], keep=TB_KEEP, fx=["red"],
             p=dict(reach=1, grip=1, eyes=1, sit=1, pull=0.5), hold=0.4),
    ])

# 54 Three Zips, Part 1 (2026-12-18 10:40 UTC; fresh Part 1 in the top-3 shape: Dad's private ritual + Dad visibly asleep in frame 1).
# New location: inside a dome tent in the snowy back yard, from your sleeping bag (new noir scene `tent`, lantern key).
# Ritual: winter backyard camp-out; coming back in, Dad always tugs the zipper three times first (zip, zip, zip = it's me).
# Tonight Dad is snoring beside you. 1:40, three zips from outside, then it keeps going all the way down. FLASH: long grey
# fingers curl round the flap; its moonlight shadow on the wall is taller than the tent; Dad's voice: "It's just me, kiddo."
# Hook formula dont-asleep-but (hookscore 92.6 STRONG; alternates 85.8 / 85.8 / 83.0 only-knows / 57.0 timestamp; hookvariety OK).
# Vote WAKE DAD / HOLD IT SHUT. Loops to the slit + Dad asleep.
TZ_KEEP = (150, 600, 600, 1380)   # the slit + fingers + eyes, and Dad's sleeping face
ZIPS = dict(
    slug="54-three-zips", part=1, style="noir", title="Three Zips", series="THREE ZIPS, PART 1", amb="winterwin", amb_map=True, end=3.0,
    choice=(("WAKE DAD", "wake"), ("HOLD IT SHUT", "hand")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment wake, or hold. Follow for Part 2.",
    shots=[
        dict(scene="tent", hook="Don't unzip it. Dad's asleep, but his three zips are outside.", card="DAD'S ASLEEP. IT'S ZIPPING.",
             cam=[1.3, 1.38, 0.44, 0.5], keep=TZ_KEEP, sfx=["zip"], p=dict(open=0.5, fingers=0.9, eyes=0.8)),
        dict(scene="tent", text="Every winter, Dad and I camp out back.", cam=[1.05, 1.15, 0.5, 0.5], p=dict()),
        dict(scene="tent", text="Coming in, he always tugs it three times. Zip, zip, zip.", cam=[1.9, 2.2, 0.5, 0.36], sfx=["zip3"], p=dict(tug=1)),
        dict(scene="tent", text="Tonight he's snoring beside me.", cam=[1.8, 2.0, 0.26, 0.82], sfx=["snore"], p=dict()),
        dict(scene="tent", text="One forty. Zip... zip... zip.", cam=[2.2, 2.4, 0.5, 0.33], sfx=["zip3"], p=dict(tug=1, lamp=0.85)),
        dict(scene="tent", text="It keeps going. All the way down.", cam=[1.4, 1.6, 0.5, 0.5], sfx=["zip"], p=dict(open=[0, 0.75], lamp=0.85)),
        dict(scene="tent", text="Long grey fingers curl through...", cam=[1.3, 1.45, 0.47, 0.5], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(open=0.8, fingers=[0, 1], eyes=[0, 1])),
        dict(scene="tent", text="Its shadow's taller than the tent.", cam=[1.0, 1.1, 0.6, 0.45], fx=["red"], sfx=["creak"], p=dict(open=0.8, fingers=1, eyes=1, shadow=[0, 1])),
        dict(scene="tent", text="Then, in Dad's voice... It's just me, kiddo.", cam=[1.9, 2.1, 0.48, 0.44], fx=["red"], p=dict(open=0.8, fingers=1, eyes=1, shadow=1, lamp=0.8)),
        dict(scene="tent", text="Wake Dad... or hold it shut?", cam=[1.3, 1.34, 0.44, 0.5], keep=TZ_KEEP, fx=["red"],
             p=dict(open=0.5, fingers=1, eyes=1, shadow=0.6), hold=0.4),
    ])

# 55 One More Log, Part 1 (2026-12-18 11:40 UTC, PREPPED for the ~16:20 UTC slot; render after Three Zips posts so the backlog
# stays at 2). Grandpa's ritual (he feeds the woodstove at 3 AM: latch, log, "One more log, buddy.") + his empty rocking chair
# with his red cap in frame (he's in Florida). New location: Grandpa's log cabin, from the couch by the stove (new noir scene
# `woodstove`, firelight key; sound `stove_log` = CC0 latch + hinge + wood impact + flame breath; amb fire). FLASH ~60%: something
# kneels at the stove, holding the log IN the flames; then Grandpa's line comes from IT; its head turns toward you. Hook formula only-knows (hookscore 84.4 STRONG;
# alternates 84.4 dont-other / 83.0 timestamp; hookvariety run of 1 OK). Vote STAY STILL / RUN UPSTAIRS. Loops to the stove.
WS_KEEP = (290, 480, 840, 1240)   # the stove door + the hand + log in the flames + the kneeling figure's head
LOG = dict(
    slug="55-one-more-log", part=1, style="noir", title="One More Log", series="ONE MORE LOG, PART 1", amb="fire", amb_map=True, end=3.0,
    choice=(("STAY STILL", "eye"), ("RUN UPSTAIRS", "run")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment still, or run. Follow for Part 2.",
    shots=[
        dict(scene="woodstove", hook="Only your grandpa feeds the stove at 3 AM. He's in Florida.", card="GRANDPA'S AWAY. WHO'S THIS?",
             cam=[1.3, 1.38, 0.5, 0.55], keep=WS_KEEP, sfx=["heart"], p=dict(door=1, thing=1, arm=1, turn=0.15)),
        dict(scene="woodstove", text="I sleep by Grandpa's stove all winter.", cam=[1.05, 1.15, 0.5, 0.6], p=dict(door=0)),
        dict(scene="woodstove", text="At three, he drops one log in. One more log, buddy.", cam=[1.7, 1.9, 0.5, 0.64], sfx=["stove_log"], p=dict(door=[0, 1], fire=[0.8, 1.2])),
        dict(scene="woodstove", text="He's in Florida. But at 3 AM... clack. Thunk.", cam=[1.9, 2.1, 0.17, 0.64], sfx=["stove_log"], p=dict(door=[0, 1], fire=[0.8, 1.2])),
        dict(scene="woodstove", text="Something's kneeling at the stove...", cam=[1.15, 1.3, 0.58, 0.52], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(door=1, thing=[0.3, 1], arm=[0.4, 1])),
        dict(scene="woodstove", text="holding the log right in the flames.", cam=[2.2, 2.4, 0.5, 0.63], fx=["red"], sfx=["fireburst"], p=dict(door=1, thing=1, arm=1, fire=1.3)),
        dict(scene="woodstove", text="Then, in Grandpa's voice... One more log, buddy.", cam=[1.5, 1.65, 0.66, 0.42], fx=["red"], sfx=["creak"], p=dict(door=1, thing=1, arm=1, turn=0.1)),
        dict(scene="woodstove", text="Its head turns... toward me.", cam=[1.9, 2.1, 0.7, 0.34], fx=["red"], p=dict(door=1, thing=1, arm=1, turn=[0, 1])),
        dict(scene="woodstove", text="Stay still... or run upstairs?", cam=[1.3, 1.34, 0.5, 0.55], keep=WS_KEEP, fx=["red"],
             p=dict(door=1, thing=1, arm=1, turn=1), hold=0.4),
    ])

# 56 Password, Part 1 (2026-12-18 13:40 UTC, PREPPED = the Three Squeezes spin-off due Dec 19: sibling ritual + the sibling provably
# away in frame 1, new location). Christmas-break blanket fort in the living room, from your pillow (new noir scene `fort`: fairy-
# light key, plaid blanket wall that things outside show through only as RELIEF; her empty sleeping bag + stuffed reindeer; the baby
# monitor = proof she's upstairs with the flu). Ritual: to get in, she taps the blanket twice, you whisper "Password?", she says
# "Cocoa." 1:20 tap, tap -> "Cocoa." before you even ask; FLASH ~58%: a face pushes into the blanket from outside, far too long to
# be hers; she's still coughing on the monitor; the fairy lights die one by one around it. New sounds fort_tap + monitor_cough.
# Hook formula dont-away (hookscore 85.6 STRONG; alternates 85.6 dont-away "Don't answer..." / 83.0 timestamp / 80.0 only-knows;
# hookvariety run of 1 OK). Vote LET HER IN / STAY QUIET. Loops to the face in the blanket + the monitor.
FT_KEEP = (300, 480, 780, 1260)   # the face in the blanket + the baby monitor (she's upstairs)
FORT = dict(
    slug="56-password", part=1, style="noir", title="Password", series="PASSWORD, PART 1", amb="house", amb_map=True, end=3.0,
    choice=(("LET HER IN", "hand"), ("STAY QUIET", "eye")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment in, or quiet. Follow for Part 2.",
    shots=[
        dict(scene="fort", hook="Don't say the password. Your sister's upstairs, but it knows it.", card="SHE'S UPSTAIRS. IT'S TAPPING.",
             cam=[1.3, 1.38, 0.56, 0.5], keep=FT_KEEP, sfx=["heart"], p=dict(press=1, mouth=0.3, mon=1, lights=1)),
        dict(scene="fort", text="Christmas break, my sister and I sleep in a blanket fort.", cam=[1.02, 1.12, 0.5, 0.52], p=dict(mon=0.3)),
        dict(scene="fort", text="She taps twice. Password?... Cocoa.", cam=[1.9, 2.1, 0.62, 0.6], sfx=["fort_tap"], p=dict(tap=1, mon=0.3)),
        dict(scene="fort", text="Tonight she's upstairs, sick. I hear her on the monitor.", cam=[2.0, 2.2, 0.58, 0.74], sfx=["monitor_cough"], p=dict(mon=1)),
        dict(scene="fort", text="One twenty. Tap... tap.", cam=[2.2, 2.4, 0.62, 0.6], sfx=["fort_tap"], p=dict(tap=1, mon=0.3, lights=0.95)),
        dict(scene="fort", say="Cocoa.", voice="sister", cam=[1.5, 1.6, 0.54, 0.5], p=dict(press=[0, 0.25], mon=0.3)),
        dict(scene="fort", text="Then a face pushes into the blanket...", cam=[1.15, 1.3, 0.52, 0.5], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(press=[0.25, 1], mon=0.3)),
        dict(scene="fort", text="way too long to be hers.", cam=[1.6, 1.75, 0.5, 0.52], fx=["red"], sfx=["creak"], p=dict(press=1, mouth=[0, 0.6], fingers=[0, 1])),
        dict(scene="fort", text="And she's still coughing upstairs.", cam=[1.9, 2.1, 0.66, 0.74], fx=["red"], sfx=["monitor_cough"], p=dict(press=1, mouth=0.6, fingers=1, mon=1)),
        dict(scene="fort", text="The lights go out... one by one.", cam=[1.05, 1.15, 0.5, 0.5], fx=["red"], p=dict(press=1, mouth=0.6, fingers=1, lights=[1, 0.4], shadow=[0, 1])),
        dict(scene="fort", text="Let her in... or stay quiet?", cam=[1.3, 1.34, 0.56, 0.5], keep=FT_KEEP, fx=["red"],
             p=dict(press=1, mouth=0.4, fingers=1, mon=1, lights=0.9), hold=0.4),
    ])

# 54 Three Zips, Part 2 (2026-12-18 20:50 UTC). Part 1 hit 351 IG views / 16.7 s avg in 4 h = 2.2x the median of the last 10
# (157) -> due Part 2 as the next Reel (Password moves one slot). Vote: HOLD IT SHUT 1. You held the zipper; it tugged three
# times and let go; Dad's snoring stopped; then zip, zip, zip RIGHT NEXT TO YOU: Dad's bag unzips from the inside; FLASH: long
# grey fingers spread out of it; its head turns, Dad's eyes wide open and pale; then from OUTSIDE the tent, the real Dad: "Kiddo?
# It's me. Let me in." New tent params bag / bagfingers / dadeyes / still. Vote OPEN IT / STAY STILL. Loops to Dad's bag + door.
TZ2_KEEP = (40, 1150, 660, 1600)   # Dad's face + the unzipped bag with the fingers (big at phone size)
ZIPS2 = dict(
    slug="54-three-zips", part=2, style="noir", title="Three Zips, Part 2", series="THREE ZIPS, PART 2", amb="winterwin", amb_map=True, end=3.0,
    choice=(("OPEN IT", "hand"), ("STAY STILL", "eye")), ask_foot="THE WINNER DECIDES PART 3",
    outro="Comment open, or still. Follow for Part 3.",
    shots=[
        dict(scene="tent", hook="Don't let go. Dad's asleep, but his sleeping bag is unzipping.", card="DAD'S ASLEEP. HIS BAG ISN'T.",
             cam=[1.45, 1.52, 0.34, 0.8], keep=TZ2_KEEP, sfx=["zip"], p=dict(bag=0.7, bagfingers=0.8, still=1)),
        dict(scene="tent", text="You voted hold it shut. So I grabbed the zipper with both hands.", cam=[1.9, 2.1, 0.5, 0.4], p=dict(tug=1)),
        dict(scene="tent", text="It tugged three times... then let go.", cam=[2.2, 2.4, 0.5, 0.33], sfx=["zip3"], p=dict(tug=[1, 0])),
        dict(scene="tent", text="Even Dad stopped snoring.", cam=[1.8, 2.0, 0.26, 0.82], p=dict(still=1)),
        dict(scene="tent", text="Then, right next to me... zip... zip... zip.", cam=[1.5, 1.7, 0.36, 0.86], sfx=["zip3"], p=dict(still=1, bag=[0, 0.35])),
        dict(scene="tent", text="Dad's bag was opening from the inside...", cam=[1.25, 1.4, 0.36, 0.84], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(still=1, bag=[0.35, 1], bagfingers=[0, 1])),
        dict(scene="tent", text="and those weren't Dad's fingers.", cam=[2.0, 2.2, 0.38, 0.9], fx=["red"], sfx=["creak"], p=dict(still=1, bag=1, bagfingers=1)),
        dict(scene="tent", text="His head turned... eyes wide open.", cam=[2.4, 2.6, 0.24, 0.81], fx=["red"], p=dict(still=1, bag=1, bagfingers=1, dadeyes=[0, 1])),
        dict(scene="tent", text="Then, from outside the tent...", cam=[1.4, 1.55, 0.5, 0.45], fx=["red"], p=dict(still=1, bag=1, bagfingers=1, dadeyes=1, lamp=0.85)),
        dict(scene="tent", say="Kiddo, it's me. Let me in.", voice="dad", cam=[1.9, 2.1, 0.5, 0.4], fx=["red"], sfx=["zip3"], p=dict(still=1, bag=1, bagfingers=1, dadeyes=1, tug=1, lamp=0.85)),
        dict(scene="tent", text="Open it... or stay still?", cam=[1.45, 1.48, 0.34, 0.8], keep=TZ2_KEEP, fx=["red"],
             p=dict(still=1, bag=1, bagfingers=1, dadeyes=1), hold=0.4),
    ])

# 57 Night Train, Part 1 (2026-12-18 21:40 UTC, PREPPED = the Three Zips spin-off due Dec 19: Dad ritual + Dad provably asleep in
# frame 1 + a sound ritual through a thin barrier, new location). Overnight Christmas train to Grandma's, from the top bunk of a
# sleeper compartment (NEW noir scene `train` still TO BUILD: frosted-glass compartment door with a corridor lamp behind it = the key
# light, Dad asleep on the bottom bunk under the window, snow streaking past the black window, sway). Ritual: coming back from the
# snack car Dad knocks tap tap... tap and says "Tickets, please." Tonight he's asleep below you; 2:10 the knock comes anyway, then
# "Tickets, please." in his voice; FLASH ~55%: a shadow fills the frosted glass, too tall for the corridor; Dad still snoring; the
# handle starts to turn. Hook dont-asleep-but 85.6 STRONG (alternate dont-asleep-but 85.6 "Don't answer the knock...", timestamp 62.6,
# only-knows 49.4; hookvariety run of 1 OK). Vote ANSWER / STAY QUIET. Loops to the door glass + Dad's bunk.
TR_KEEP = (230, 560, 850, 1280)   # the frosted door with the silhouette + Dad asleep on the bottom bunk
TRAIN = dict(
    slug="57-night-train", part=1, style="noir", title="Night Train", series="NIGHT TRAIN, PART 1", amb="house", amb_map=True, end=3.0,
    choice=(("ANSWER", "hand"), ("STAY QUIET", "eye")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment answer, or quiet. Follow for Part 2.",
    shots=[
        dict(scene="train", hook="Don't open your door. Dad's asleep below you, but he's knocking.", card="DAD'S ASLEEP. WHO'S KNOCKING?",
             cam=[1.3, 1.38, 0.45, 0.55], keep=TR_KEEP, sfx=["heart", "knock_glass"], p=dict(shadow=0.7, knuckle=1, dad=1)),
        dict(scene="train", text="Every Christmas, Dad and I ride the night train.", cam=[1.02, 1.12, 0.5, 0.5], p=dict(dad=0)),
        dict(scene="train", text="Back from the snack car, he knocks. Tap tap... tap. Tickets, please.", cam=[1.8, 2.0, 0.42, 0.45], sfx=["knock_glass"], p=dict(knuckle=1, shadow=0.3)),
        dict(scene="train", text="Tonight he's on the bottom bunk. Snoring.", cam=[1.8, 2.0, 0.6, 0.8], sfx=["snore"], p=dict(dad=1)),
        dict(scene="train", text="Two ten. Tap tap... tap.", cam=[2.2, 2.4, 0.42, 0.45], sfx=["knock_glass"], p=dict(dad=1, knuckle=1, shadow=0.3)),
        dict(scene="train", say="Tickets, please.", voice="dad", cam=[1.5, 1.6, 0.42, 0.45], p=dict(dad=1, shadow=[0.3, 0.5])),
        dict(scene="train", text="Now a shadow fills the frosted glass...", cam=[1.15, 1.3, 0.45, 0.45], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(dad=1, shadow=[0.5, 1])),
        dict(scene="train", text="way too tall for the hallway.", cam=[1.6, 1.75, 0.45, 0.3], fx=["red"], sfx=["creak"], p=dict(dad=1, shadow=1, fingers=[0, 1])),
        dict(scene="train", text="And Dad's still snoring below me.", cam=[1.9, 2.1, 0.6, 0.8], fx=["red"], sfx=["snore"], p=dict(dad=1, shadow=1, fingers=1)),
        dict(scene="train", text="Then the handle turns...", cam=[2.0, 2.2, 0.62, 0.5], fx=["red"], sfx=["latch"], p=dict(dad=1, shadow=1, fingers=1, handle=[0, 1])),
        dict(scene="train", text="Answer it... or stay quiet?", cam=[1.3, 1.34, 0.45, 0.55], keep=TR_KEEP, fx=["red"],
             p=dict(dad=1, shadow=0.8, handle=1), hold=0.4),
    ])

# 54 Three Zips, Part 3 (2026-12-19 03:40 UTC). Part 2 hit 599 IG views / 18.4 s avg (best hold we have) = ~3.6x the median of
# the last 10 -> due Part 3 as the next Reel (Night Train slides one slot). Vote: OPEN IT 1 (cambria57760). You opened the flap:
# nobody, just snow. Behind you Dad's bag zips itself shut, zip zip zip, and he's snoring again like nothing happened. Then three
# tugs on the flap, a shadow rises up the tent wall, and it talks in YOUR voice: "Dad... it's me. Let me in." Escalation = the
# mimic now has the narrator's voice (not the text-message twist). Hook dont-asleep-but 87.0 STRONG (alts 54.8 timestamp, 35.4
# you-did). Vote WAKE DAD / RUN. Loops to the shadow on the door panel + Dad asleep.
TZ3_KEEP = (150, 600, 600, 1380)
ZIPS3 = dict(
    slug="54-three-zips", part=3, style="noir", title="Three Zips, Part 3", series="THREE ZIPS, PART 3", amb="winterwin", amb_map=True, end=3.0,
    choice=(("WAKE DAD", "wake"), ("RUN", "run")), ask_foot="THE WINNER DECIDES PART 4",
    outro="Comment wake, or run. Follow for Part 4.",
    shots=[
        dict(scene="tent", hook="Don't let it in. Dad's asleep, but it's using your voice.", card="IT HAS YOUR VOICE NOW.",
             cam=[1.3, 1.38, 0.5, 0.45], keep=TZ3_KEEP, sfx=["zip3"], p=dict(shadow=1, tug=1)),
        dict(scene="tent", text="You voted... open it. So I did.", cam=[1.8, 2.0, 0.5, 0.42], sfx=["zip"], p=dict(open=[0, 0.85])),
        dict(scene="tent", text="Nobody. Just snow.", cam=[1.3, 1.45, 0.5, 0.45], p=dict(open=0.85, lamp=0.9)),
        dict(scene="tent", text="Then, behind me... zip, zip, zip. Dad's bag zipped itself shut.", cam=[1.5, 1.7, 0.36, 0.86], sfx=["zip3"],
             p=dict(open=0.85, bag=[1, 0], still=1)),
        dict(scene="tent", text="And he was snoring again.", cam=[1.8, 2.0, 0.26, 0.82], sfx=["snore"], p=dict(open=0.85)),
        dict(scene="tent", text="I zipped it shut. It tugged back. Three times.", cam=[2.2, 2.4, 0.5, 0.33], sfx=["zip3"], p=dict(open=[0.85, 0], tug=1, lamp=0.85)),
        dict(scene="tent", text="Then its shadow rose up the wall...", cam=[1.3, 1.45, 0.62, 0.38], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(shadow=[0, 1], lamp=0.8)),
        dict(scene="tent", text="and it spoke in my voice. Dad... it's me. Let me in.", cam=[1.5, 1.65, 0.6, 0.32], fx=["red"], sfx=["creak"],
             p=dict(shadow=1, tug=1, lamp=0.8)),
        dict(scene="tent", text="Dad didn't even stir.", cam=[1.8, 2.0, 0.26, 0.82], fx=["red"], p=dict(shadow=0.8)),
        dict(scene="tent", text="Wake Dad... or run?", cam=[1.3, 1.34, 0.5, 0.45], keep=TZ3_KEEP, fx=["red"],
             p=dict(shadow=1, tug=1), hold=0.4),
    ])

# 54 Three Zips Part 4 (prepped 2026-12-19 06:40 UTC, WAKE DAD branch: first P3 vote on YouTube). The real Dad wakes (normal eyes,
# finger to lips), the mimic outside claims to be YOU, Dad asks the family's camp question, and the thing answers first.
ZIPS4 = dict(
    slug="54-three-zips", part=4, style="noir", title="Three Zips, Part 4", series="THREE ZIPS, PART 4", amb="winterwin", amb_map=True, end=3.0,
    choice=(("SAY IT", "say"), ("STAY QUIET", "quiet")), ask_foot="THE WINNER DECIDES PART 5",
    outro="Comment say it, or stay quiet. Follow for Part 5.",
    shots=[
        dict(scene="tent", hook="Don't answer Dad. The thing outside answered first.", card="IT ANSWERED FIRST.",
             cam=[1.3, 1.38, 0.3, 0.78], keep=TZ3_KEEP, p=dict(dadawake=1, dadlook=-1, shadow=1)),
        dict(scene="tent", text="You voted... wake Dad. So I shook him.", cam=[1.8, 2.0, 0.26, 0.82], sfx=["cloth"], p=dict(dadawake=[0, 1], dadlook=1)),
        dict(scene="tent", text="Finger to his lips.", cam=[1.5, 1.6, 0.3, 0.76], p=dict(dadawake=1, dadlook=1, shh=[0, 1])),
        dict(scene="tent", text="Then my voice, outside... Dad, that's not me in there.", cam=[1.3, 1.45, 0.62, 0.38], sfx=["creak"],
             p=dict(dadawake=1, dadlook=-1, shh=1, shadow=[0.4, 1], lamp=0.85)),
        dict(scene="tent", text="Dad asked our camp question. What did we name the canoe?", cam=[2.0, 2.2, 0.27, 0.8], p=dict(dadawake=1, dadlook=[-1, 1], shadow=1, lamp=0.85)),
        dict(scene="tent", text="I opened my mouth...", cam=[2.2, 2.4, 0.5, 0.45], flash=True, fx=["shake"], sfx=["sting"], p=dict(dadawake=1, shadow=1, tug=1, lamp=0.8)),
        dict(scene="tent", text="and outside, my voice said it first. Biscuit.", cam=[1.4, 1.55, 0.6, 0.34], fx=["red"], p=dict(dadawake=1, dadlook=-1, shadow=1, tug=1, lamp=0.8)),
        dict(scene="tent", text="Dad slid away from me.", cam=[1.8, 2.0, 0.26, 0.82], fx=["red"], sfx=["cloth"], p=dict(dadawake=1, dadlook=1, shadow=1)),
        dict(scene="tent", text="Say it too... or stay quiet?", cam=[1.3, 1.34, 0.3, 0.78], keep=TZ3_KEEP, fx=["red"],
             p=dict(dadawake=1, dadlook=-1, shadow=1, tug=1), hold=0.4),
    ])

# 58 Hairbrush (2026-12-19 10:50 UTC): fresh Part 1, a MOM ritual (four Dad stories in a row before it). Mom brushes your hair
# every night: three long strokes, then two taps of the brush on the headboard. Tonight she fell asleep mid-ritual on top of your
# covers, brush still in her hand (frame 1 = her sleeping hand + brush + your hair being pulled back by nobody). 1:40 AM the
# strokes start again; her hand hasn't moved; two taps behind your head; FLASH (~60%): the dark window mirrors the room: a long
# pale face leaning over your shoulder; its grey fingers are in your hair; in Mom's voice: "Hold still, sweetheart." New scene
# `hairbrush`, new sfx `brush`. Hook dont-asleep-but (hookscore 85.6 STRONG; alts only-knows 78.6 / question 37.8).
HB_KEEP = (120, 940, 640, 1200)   # your hair + the brush in Mom's hand + her face
HAIR = dict(
    slug="58-hairbrush", part=1, style="noir", title="Hairbrush", series="HAIRBRUSH, PART 1", amb="bedroom", amb_map=True, end=3.0,
    choice=(("HOLD STILL", "still"), ("WAKE MOM", "wake")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment hold still, or wake Mom. Follow for Part 2.",
    shots=[
        dict(scene="hairbrush", hook="Don't hold still. Mom's asleep, but someone's brushing your hair.", card="MOM'S ASLEEP. WHO'S BRUSHING?",
             cam=[1.3, 1.38, 0.38, 0.6], keep=HB_KEEP, sfx=["brush"], p=dict(stroke=1)),
        dict(scene="hairbrush", text="Every night, Mom brushes my hair. Three strokes, then two taps.", cam=[1.5, 1.65, 0.3, 0.72], sfx=["brush"], p=dict(stroke=1)),
        dict(scene="hairbrush", text="Tonight she fell asleep mid-brush.", cam=[1.8, 2.0, 0.45, 0.6], p=dict()),
        dict(scene="hairbrush", text="One forty. The strokes start again.", cam=[1.05, 1.15, 0.5, 0.55], sfx=["brush"], p=dict(stroke=[0, 1])),
        dict(scene="hairbrush", text="Her hand never moved.", cam=[2.2, 2.4, 0.44, 0.6], p=dict(stroke=1)),
        dict(scene="hairbrush", text="Two taps... behind me.", cam=[1.6, 1.75, 0.25, 0.75], sfx=["knock_wall"], p=dict(stroke=0.4, lamp=0.9)),
        dict(scene="hairbrush", text="In the dark window... it's leaning over me.", cam=[1.7, 1.9, 0.24, 0.2], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(refl=[0.2, 1], stroke=1, lamp=0.85)),
        dict(scene="hairbrush", text="Its long grey fingers are in my hair.", cam=[1.6, 1.75, 0.2, 0.76], fx=["red"], sfx=["brush"], p=dict(refl=1, stroke=1, fingers=[0.3, 1], lamp=0.85)),
        dict(scene="hairbrush", say="Hold still, sweetheart. Mommy's almost done.", voice="mom", cam=[1.25, 1.4, 0.5, 0.35], fx=["red"], p=dict(refl=1, stroke=1, fingers=1, lamp=0.85)),
        dict(scene="hairbrush", text="Hold still... or wake Mom?", cam=[1.3, 1.34, 0.38, 0.6], keep=HB_KEEP, fx=["red"],
             p=dict(stroke=1, fingers=1, refl=1), hold=0.4),
    ])

# 58 Hairbrush, Part 2 (2026-12-19 19:50 UTC). Part 1 hit 1,091 IG views / 12.3 s avg in 6 h = 3.4x the median of the last 10
# (320) and 811 YouTube views -> due Part 2 as the next Reel (Pocket Watch moves one slot). No votes yet, so the story takes the
# braver branch without claiming a vote: you don't hold still, you whisper "Mom". She wakes, looks PAST you at the window, and
# doesn't scream: she taps the brush twice on the headboard (the ritual's taps were never for you). FLASH (~60%): in the window
# it's braiding your hair around its fingers. Mom: "Don't turn around, baby. Let it finish." New hairbrush params eyes / gaze /
# smile / lift. Hook other (hookscore 87.0 STRONG; the timestamp alt scored 100 but timestamp holds worst on IG, 26.8 % vs other 35.9 %; alts dont-other 85.6 / 45.0). Vote TURN AROUND / CUT IT FREE.
HAIR2 = dict(
    slug="58-hairbrush", part=2, style="noir", title="Hairbrush, Part 2", series="HAIRBRUSH, PART 2", amb="bedroom", amb_map=True, end=3.0,
    choice=(("TURN AROUND", "eye"), ("CUT IT FREE", "hand")), ask_foot="THE WINNER DECIDES PART 3",
    outro="Comment turn around, or cut it free. Follow for Part 3.",
    shots=[
        dict(scene="hairbrush", hook="Mom's awake now. But your hair is still being brushed.", card="MOM'S AWAKE. WHO'S BRUSHING?",
             cam=[1.3, 1.38, 0.38, 0.6], keep=HB_KEEP, sfx=["brush"], p=dict(stroke=1, eyes=1, gaze=-1, fingers=0.6, still=1)),
        dict(scene="hairbrush", text="So I didn't hold still. I whispered... Mom.", cam=[1.8, 2.0, 0.45, 0.6], sfx=["brush"], p=dict(stroke=1)),
        dict(scene="hairbrush", text="Her eyes opened. She looked past me, at the window.", cam=[2.2, 2.4, 0.5, 0.52], p=dict(stroke=1, eyes=[0, 1], gaze=[0, -1])),
        dict(scene="hairbrush", text="And she didn't scream.", cam=[1.5, 1.62, 0.56, 0.46], p=dict(stroke=1, eyes=1, gaze=-1, still=1)),
        dict(scene="hairbrush", text="She tapped the brush twice on the headboard.", cam=[1.6, 1.75, 0.35, 0.66], sfx=["knock_wall"], p=dict(stroke=0.5, eyes=1, gaze=-1, lift=[0, 1], still=1)),
        dict(scene="hairbrush", text="Behind me... the brushing stopped.", cam=[1.5, 1.6, 0.3, 0.7], p=dict(eyes=1, gaze=-1, lift=1, still=1, lamp=0.9)),
        dict(scene="hairbrush", text="In the window... it was braiding my hair around its fingers.", cam=[1.7, 1.9, 0.24, 0.2], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(refl=[0.2, 1], fingers=1, stroke=0.3, eyes=1, gaze=-1, lift=1, still=1, lamp=0.85)),
        dict(scene="hairbrush", say="Don't turn around, baby. Let it finish.", voice="mom", cam=[2.0, 2.2, 0.52, 0.5], fx=["red"], p=dict(refl=1, fingers=1, eyes=1, gaze=0, smile=1, lift=1, still=1, lamp=0.85)),
        dict(scene="hairbrush", text="Three strokes, two taps. They were never for me.", cam=[1.6, 1.75, 0.2, 0.76], fx=["red"], sfx=["brush"], p=dict(refl=1, fingers=1, stroke=1, eyes=1, gaze=-1, lift=1, still=1, lamp=0.85)),
        dict(scene="hairbrush", text="Turn around... or cut it free?", cam=[1.3, 1.34, 0.38, 0.6], keep=HB_KEEP, fx=["red"],
             p=dict(stroke=1, fingers=1, refl=1, eyes=1, gaze=-1, smile=1, still=1), hold=0.4),
    ])

# 2026-12-19 Reel 59 "Radiator" (fresh Part 1, only-knows hook after dont-asleep-but Hairbrush). Old apartment in a snowstorm. Every
# night Mom taps the radiator pipe twice with a spoon "so the pipes know we're home". Tonight she fell asleep in her armchair, spoon
# in her hand (frame 1 = Mom asleep + the spoon + the tap ring climbing the riser pipe). 2:10: two taps come up the pipe from the
# basement, then inside the wall, then right behind the radiator. FLASH (~62% of words): grey fingers curl over the radiator from the
# wall side; under it, a flat pale face on the floor. In Mom's voice: "Tap back, baby. Let Mommy in." New scene `radiator`, new sfx
# `pipetap` (_far / _near). Hook only-knows (hookscore 85.6 STRONG; alts dont-asleep-but 85.8 = 3rd in a row, only-knows 80.0).
RD_KEEP = (160, 700, 830, 1170)   # radiator + Mom's face + spoon
RAD = dict(
    slug="59-radiator", part=1, style="noir", title="Radiator", series="RADIATOR, PART 1", amb="house", amb_map=True, end=3.0,
    choice=(("TAP BACK", "tap"), ("WAKE MOM", "wake")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment tap back, or wake Mom. Follow for Part 2.",
    shots=[
        dict(scene="radiator", hook="Only your mom taps the radiator. She's asleep, but it's tapping.", card="MOM'S ASLEEP. WHO'S TAPPING?",
             cam=[1.3, 1.34, 0.55, 0.5], keep=RD_KEEP, sfx=["pipetap"], p=dict(tap=1, src=0.6)),
        dict(scene="radiator", text="Every night, Mom taps it twice, so the cold stays out.", cam=[1.5, 1.65, 0.62, 0.62], sfx=["pipetap"], p=dict(tap=1, src=1)),
        dict(scene="radiator", text="Tonight she fell asleep first.", cam=[1.9, 2.1, 0.72, 0.6], p=dict()),
        dict(scene="radiator", text="Two ten. Two taps... from the basement.", cam=[1.6, 1.75, 0.16, 0.72], sfx=["pipetap_far"], p=dict(tap=1, src=0, steam=0.3)),
        dict(scene="radiator", text="Then... right behind the radiator.", cam=[1.4, 1.55, 0.3, 0.6], sfx=["pipetap", "pipetap_near"], p=dict(tap=1, src=[0.5, 1], lamp=0.92)),
        dict(scene="radiator", text="Grey fingers curl over it.", cam=[1.8, 2.0, 0.36, 0.55], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(fingers=[0.2, 1], lamp=0.85, steam=0)),
        dict(scene="radiator", text="Under it, a flat white face is smiling.", cam=[1.9, 2.05, 0.36, 0.76], fx=["red"], p=dict(fingers=1, face=[0.2, 1], lamp=0.85)),
        dict(scene="radiator", say="Tap back, baby. Let Mommy in.", voice="mom", cam=[1.6, 1.75, 0.34, 0.6], fx=["red"], sfx=["pipetap_near"], p=dict(fingers=1, face=1, tap=1, src=1, lamp=0.85)),
        dict(scene="radiator", text="Tap back... or wake Mom?", cam=[1.3, 1.34, 0.55, 0.5], keep=RD_KEEP, fx=["red"],
             p=dict(fingers=1, face=1), hold=0.4),
    ])

# 2026-12-19 Reel 60 "Rocking Chair" (fresh Part 1, Grandma's ritual; dont-asleep-but hook after only-knows Radiator). Sleeping
# over at Grandma's: she rocks in her rocking chair beside the bed until you fall asleep (creak... creak). Tonight she fell asleep
# first and the chair stopped. 2:40 it starts rocking again; her slippers aren't touching the floor. FLASH (~60% of words): two long
# grey hands over the crest rail are rocking it, and her huge shadow on the wall has a taller one behind it; over her head a pale face
# rocks with the chair. In Grandma's voice: "Close your eyes, pumpkin. I'll rock you next." New scene `rocker` (night-light uplight
# + projected rocking shadow), new sfx `rock2` / `rock2_slow` (CC0 creak slices on the swing extremes). Hook 85.8 STRONG.
RK_KEEP = (300, 540, 720, 1320)   # chair + Grandma + crest rail
ROCK = dict(
    slug="60-rocking-chair", part=1, style="noir", title="Rocking Chair", series="ROCKING CHAIR, PART 1", amb="bedroom", amb_map=True, end=3.0,
    choice=(("CLOSE EYES", "close"), ("WAKE GRANDMA", "wake")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment close eyes, or wake Grandma. Follow for Part 2.",
    shots=[
        dict(scene="rocker", hook="Don't wake her. Grandma's asleep, but her chair is rocking.", card="GRANDMA'S ASLEEP. WHO'S ROCKING?",
             cam=[1.3, 1.34, 0.46, 0.46], keep=RK_KEEP, sfx=["rock2"], p=dict(rock=1)),
        dict(scene="rocker", text="When I sleep over, Grandma rocks me to sleep.", cam=[1.45, 1.6, 0.5, 0.6], sfx=["rock2"], p=dict(rock=0.8)),
        dict(scene="rocker", text="Tonight she fell asleep first. The chair stopped.", cam=[1.9, 2.1, 0.56, 0.45], p=dict(rock=0)),
        dict(scene="rocker", text="Two forty. Creak... creak.", cam=[1.25, 1.4, 0.5, 0.45], sfx=["rock2_slow"], p=dict(rock=[0.2, 1], lamp=0.95)),
        dict(scene="rocker", text="Her feet aren't even touching the floor.", cam=[1.8, 1.95, 0.36, 0.7], sfx=["rock2"], p=dict(rock=1)),
        dict(scene="rocker", text="Two grey hands... are rocking her chair.", cam=[1.45, 1.6, 0.6, 0.33], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(rock=1, hands=[0.2, 1], lamp=0.88)),
        dict(scene="rocker", text="Over her head... a face rocks with it.", cam=[1.7, 1.9, 0.68, 0.36], fx=["red"], sfx=["rock2"], p=dict(rock=1, hands=1, face=[0.2, 1], lamp=0.85)),
        dict(scene="rocker", say="Close your eyes, pumpkin. I'll rock you next.", voice="grandma", cam=[1.45, 1.6, 0.6, 0.42], fx=["red"], sfx=["rock2_slow"],
             p=dict(rock=1, hands=1, face=1, still=1, lamp=0.85)),
        dict(scene="rocker", text="Close your eyes... or wake Grandma?", cam=[1.3, 1.34, 0.46, 0.46], keep=RK_KEEP, fx=["red"],
             p=dict(rock=1, hands=1, face=1), hold=0.4),
    ])

# 61 Pocket Watch, Part 1 (2026-12-19 17:29 run). Sleeping over at Grandpa's on the den couch: every night he holds his pocket watch
# to your ear until the ticking puts you to sleep. Tonight he fell asleep first in his armchair; the watch dangles from his hand,
# STOPPED at ten past twelve. 2:30: tick... tock... under your pillow. You fold the corner back: a long grey hand taps its nail in
# the watch's rhythm. Then: the hand holding Grandpa's watch isn't his (his real hands are folded on his belly). In Grandpa's voice:
# "Keep listening, kiddo. You're almost asleep." New scene `pocketwatch` (dying fire = the one light), new sfx `watchtick` /
# `watchtick_pillow` / `nailtick` (ticks on shot-local 0.05 + k*0.5 s = the scene's pulse frames). Hook 84.2 STRONG (dont-asleep-but).
PW_KEEP = (400, 620, 860, 1300)   # Grandpa's face + hanging hand + watch
POCKET = dict(
    slug="61-pocket-watch", part=1, style="noir", title="Pocket Watch", pron={"tock": "tˈɑk"}, series="POCKET WATCH, PART 1", amb="fire", amb_map=True, end=3.0,
    choice=(("PUT IT BACK", "back"), ("WAKE GRANDPA", "wake")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment put it back, or wake Grandpa. Follow for Part 2.",
    shots=[
        dict(scene="pocketwatch", hook="Don't lift your pillow. Grandpa's asleep, but his watch is ticking under it.", card="GRANDPA'S ASLEEP. WHAT'S TICKING?",
             cam=[1.3, 1.36, 0.6, 0.5], keep=PW_KEEP, sfx=["watchtick_pillow"], p=dict(tick=1)),
        dict(scene="pocketwatch", text="Grandpa holds his watch to my ear till I sleep.", cam=[1.6, 1.75, 0.56, 0.72], sfx=["watchtick"], p=dict(run=1, swing=0.4)),
        dict(scene="pocketwatch", text="He fell asleep first. His watch stopped at ten past twelve.", cam=[2.3, 2.5, 0.56, 0.77], p=dict(swing=0.6)),
        dict(scene="pocketwatch", text="Two thirty. Tick... tock. Under my pillow.", cam=[1.5, 1.65, 0.32, 0.86], sfx=["watchtick_pillow"], p=dict(tick=1, lamp=0.92)),
        dict(scene="pocketwatch", text="I folded the corner back...", cam=[1.45, 1.6, 0.3, 0.86], sfx=["watchtick_pillow"], p=dict(tick=1, lift=[0, 0.45], lamp=0.9)),
        dict(scene="pocketwatch", text="A grey fingernail... is tapping in time.", cam=[2.35, 2.55, 0.27, 1.0], flash=True, fx=["shake"], sfx=["sting", "nailtick"],
             p=dict(tick=1, lift=[0.6, 1], lamp=0.88)),
        dict(scene="pocketwatch", text="The hand holding his watch... isn't Grandpa's.", cam=[1.6, 1.8, 0.62, 0.66], fx=["red"], sfx=["nailtick"], p=dict(tick=1, lift=1, swap=[0, 1], lamp=0.85)),
        dict(scene="pocketwatch", say="Keep listening, kiddo. You're almost asleep.", voice="grandpa", cam=[1.45, 1.6, 0.66, 0.5], fx=["red"], sfx=["nailtick"],
             p=dict(tick=1, lift=1, swap=1, still=1, lamp=0.85)),
        dict(scene="pocketwatch", text="Put it back... or wake Grandpa?", cam=[1.3, 1.36, 0.6, 0.5], keep=PW_KEEP, fx=["red"], sfx=["watchtick_pillow"],
             p=dict(tick=1, swap=1), hold=0.4),
    ])

# 62 Palm Circles (2026-12-19 21:50 UTC): Hairbrush spin-off (Hairbrush P1 = 3.4x median -> one spin-off in the same shape the day
# after). Same shape = a Mom TOUCH ritual done ON you while she is visibly asleep in frame 1; new location (an overnight flight home
# for Christmas, Dec 20 = peak holiday travel), new monster (a long grey arm from the gap between the seats), new twist (a DIRECT
# reveal under the reading light, not a mirror), new look (cabin, wing strobe, flight-map screen). Mom draws three circles on your
# palm, then one squeeze, every night flight; she fell asleep before takeoff; 2:10 the circles start; her hands are folded in her
# lap; FLASH ~62%: the arm; its fingers close round yours; in Mom's voice: "Don't wake her, sweetie. You hold my hand now."
# New scene `planeseat`, amb `plane`, sfx `trace`. Hook only-knows 88.0 STRONG (hookvariety OK: dont-asleep-but would be a 3rd in a
# row); alts only-knows short 83.0 / timestamp 54.3 / question 37.8.
PS_KEEP = (250, 1020, 760, 1390)   # Mom's folded hands + your palm with the grey fingertip
PALM = dict(
    slug="62-palm-circles", part=1, style="noir", title="Palm Circles", series="PALM CIRCLES, PART 1", amb="plane", amb_map=True, end=3.0,
    choice=(("LET IT HOLD", "hold"), ("WAKE MOM", "wake")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment let it hold, or wake Mom. Follow for Part 2.",
    shots=[
        dict(scene="planeseat", hook="Only Mom draws circles on your palm. She's asleep, and it's still happening.", card="MOM'S ASLEEP. WHO'S TRACING?",
             cam=[1.3, 1.38, 0.52, 0.68], keep=PS_KEEP, sfx=["trace"], p=dict(trace=1)),
        dict(scene="planeseat", text="Every flight, Mom draws three circles on my palm, then squeezes.", cam=[1.5, 1.65, 0.4, 0.55], p=dict()),
        dict(scene="planeseat", text="Tonight she fell asleep first.", cam=[1.05, 1.15, 0.45, 0.45], p=dict(lamp=0.9)),
        dict(scene="planeseat", text="Two ten. Three circles... then one squeeze.", cam=[1.9, 2.1, 0.64, 0.78], sfx=["trace"], p=dict(trace=[0, 1])),
        dict(scene="planeseat", text="Mom's hands are folded in her lap.", cam=[2.2, 2.4, 0.37, 0.68], p=dict(trace=1)),
        dict(scene="planeseat", text="A long grey arm... rising out of the dark.", cam=[1.25, 1.4, 0.55, 0.75], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(arm=[0.2, 1], grip=0.15, lamp=0.85)),
        dict(scene="planeseat", text="Its fingers close around mine.", cam=[1.8, 1.95, 0.6, 0.8], fx=["red"], sfx=["cloth"], p=dict(arm=1, grip=[0.15, 0.45], lamp=0.85)),
        dict(scene="planeseat", say="Don't wake her. You hold my hand now.", voice="mom", cam=[1.4, 1.5, 0.42, 0.55], fx=["red"], p=dict(arm=1, grip=0.45, lamp=0.85)),
        dict(scene="planeseat", text="Let it hold... or wake Mom?", cam=[1.3, 1.34, 0.52, 0.68], keep=PS_KEEP, fx=["red"],
             p=dict(arm=1, grip=0.45), hold=0.4),
    ])

# 62 Palm Circles, Part 2 (2026-12-20 06:30 UTC, made on the user's handed-over task while posting is paused). Part 1 = 1,889 IG
# views / 13.3 s avg in ~5 h (our fastest Reel start) + 96 YouTube views. Vote: LET IT HOLD 1-0 (IG @dareallbabyray; no YouTube
# votes). You let it hold; it's cold but gentle, like Mom's; she never wakes. Then the wing strobe blinks and a long grey face is
# pressed to the OUTSIDE of the window: its arm goes into the wall, down to your seat. In Mom's voice: "Don't let go, sweetie.
# It's a long way down." New planeseat param `wing` (face on the glass pulses with the strobe), new vote icon `shade`.
# Vote PULL THE SHADE / CALL BUTTON (new choice, not wake Mom again). Loops to the Part 1 hook framing (your hand in its grip).
PALM2 = dict(
    slug="62-palm-circles", part=2, style="noir", title="Palm Circles, Part 2", series="PALM CIRCLES, PART 2", amb="plane", amb_map=True, end=3.0,
    choice=(("PULL THE SHADE", "shade"), ("CALL BUTTON", "bell")), ask_foot="THE WINNER DECIDES PART 3",
    outro="Comment pull the shade, or call button. Follow for Part 3.",
    shots=[
        dict(scene="planeseat", hook="You let it hold your hand. Now it won't let go.", card="IT WON'T LET GO",
             cam=[1.3, 1.38, 0.52, 0.68], keep=PS_KEEP, sfx=["cloth"], p=dict(arm=1, grip=0.45, lamp=0.9)),
        dict(scene="planeseat", text="You voted *let it hold.* So I didn't pull away.", cam=[1.8, 1.95, 0.6, 0.8], p=dict(arm=1, grip=0.45, lamp=0.9)),
        dict(scene="planeseat", text="Its fingers were cold... but gentle. Just like Mom's.", cam=[1.5, 1.65, 0.62, 0.76], sfx=["cloth"], p=dict(arm=1, grip=[0.3, 0.45], lamp=0.9)),
        dict(scene="planeseat", text="Mom never woke up. Her hands stayed in her lap.", cam=[2.2, 2.4, 0.37, 0.68], p=dict(arm=1, grip=0.45, lamp=0.9)),
        dict(scene="planeseat", text="Then the wing light blinked...", cam=[2.2, 2.4, 0.18, 0.31], p=dict(arm=1, grip=0.45, lamp=0.88)),
        dict(scene="planeseat", text="A long grey face was pressed to the *window.*", cam=[2.3, 2.5, 0.18, 0.31], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(arm=1, grip=0.45, wing=[0.2, 1], lamp=0.85)),
        dict(scene="planeseat", text="Its arm goes into the wall... all the way down to my seat.", cam=[1.2, 1.32, 0.38, 0.6], fx=["red"], sfx=["cloth"],
             p=dict(arm=1, grip=0.45, wing=1, lamp=0.85)),
        dict(scene="planeseat", say="Don't let go, sweetie. It's a long way down.", voice="mom", cam=[1.9, 2.05, 0.62, 0.8], fx=["red"],
             p=dict(arm=1, grip=0.45, wing=1, lamp=0.85)),
        dict(scene="planeseat", text="Pull the shade... or press the call button?", cam=[1.3, 1.34, 0.52, 0.68], keep=PS_KEEP, fx=["red"],
             p=dict(arm=1, grip=0.45, wing=1), hold=0.4),
    ])

# 63 The Last Line, Part 1 (2026-12-23 06:29 run; Christmas Eve seasonal, post Dec 24 UTC). Dad's Christmas Eve ritual: he reads the
# 1823 poem (public domain) from the armchair by your bed and taps your nose twice on the last line. Tonight he fell asleep mid-poem,
# the book face-down on his chest. 2:40: the poem starts again in his voice from under the bed (muffled), skips to the last line;
# a long grey finger rises over the quilt and taps your nose ONCE. New scene `bedtimebook` (tabletop tree = the one light), new sfx
# `nosetap` / `nosetap2`. Hook only-knows 77.8 STRONG (hookvariety: dont-asleep-but would be a 3rd in a row).
BB_KEEP = (330, 620, 860, 1400)   # Dad asleep with the book + the poem rising out of the under-bed dark
LASTLINE = dict(
    slug="63-last-line", part=1, style="noir", title="The Last Line", series="THE LAST LINE, PART 1", amb="bedroom", end=3.0,
    choice=(("LET IT TAP", "tap"), ("WAKE DAD", "wake")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment let it tap, or wake Dad. Follow for Part 2.",
    shots=[
        dict(scene="bedtimebook", hook="Don't look under your bed. Dad's asleep, but his poem keeps going.", card="DAD'S ASLEEP. WHO'S READING?",
             cam=[1.3, 1.38, 0.6, 0.52], keep=BB_KEEP, p=dict(words=1, line=1)),
        dict(scene="bedtimebook", text="Every Christmas Eve, on the last line, Dad taps my nose twice.", cam=[1.5, 1.65, 0.68, 0.5], sfx=["nosetap2"], p=dict()),
        dict(scene="bedtimebook", text="Two forty. It starts again... under my bed.", cam=[1.35, 1.45, 0.6, 0.56], sfx=["snore"], p=dict(words=[0, 1], line=0, lamp=0.92)),
        dict(scene="bedtimebook", text="Dad's voice. But his book is still on his chest.", cam=[2.1, 2.3, 0.72, 0.56], p=dict(lamp=0.92)),
        dict(scene="bedtimebook", say="And to all... a good night.", voice="dad", muffle=True, cam=[1.3, 1.4, 0.56, 0.55], p=dict(words=1, line=1, lamp=0.9)),
        dict(scene="bedtimebook", text="A long grey finger... rose over my quilt.", cam=[1.35, 1.5, 0.68, 0.74], flash=True, fx=["shake"], sfx=["sting", "cloth"],
             p=dict(finger=[0.2, 1], still=1, lamp=0.88)),
        dict(scene="bedtimebook", text="It tapped my nose. Once.", cam=[1.5, 1.7, 0.6, 0.66], fx=["red"], sfx=["nosetap"], p=dict(finger=1, tap=0.47, still=1, lamp=0.86)),
        dict(scene="bedtimebook", say="One more tap, kiddo. Then you sleep down here.", voice="dad", muffle=True, cam=[1.4, 1.55, 0.7, 0.75], fx=["red"],
             p=dict(finger=1, still=1, lamp=0.85)),
        dict(scene="bedtimebook", text="Let it tap... or wake Dad?", cam=[1.3, 1.36, 0.6, 0.52], keep=BB_KEEP, fx=["red"], p=dict(words=1, line=1, finger=0.42), hold=0.4),
    ])

# 2026-12-24 01:29 run: Last Line hook swapped only-knows (77.8, IG hold 29.6 %) -> dont-asleep-but 85.6 (IG hold 38.0 %, best proven).
# Reel 64 - Spider Fingers (2026-12-23 07:29 run): Christmas-morning seasonal, post Dec 25 UTC. Grandma's ritual: on Christmas
# morning she walks two fingers up your arm like a spider = "Santa came". She's asleep on an air mattress on your floor, both hands
# folded on her chest; two grey fingers walk up your arm anyway. Hook formula dont-asleep-but (best hold 38 %), 85.6 STRONG.
AB_KEEP = (110, 880, 640, 1420)   # Grandma's folded hands + the fingers on your wrist/forearm
SPIDER = dict(
    slug="64-spider-fingers", part=1, style="noir", title="Spider Fingers", series="SPIDER FINGERS, PART 1", amb="bedroom", amb_map=True, end=3.0,
    choice=(("PEEK", "eye"), ("PLAY DEAD", "sleep")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment peek, or play dead. Follow for Part 2.",
    shots=[
        dict(scene="airbed", hook="Don't move. Grandma's asleep, but her fingers aren't.", card="GRANDMA'S ASLEEP. WHOSE FINGERS?",
             cam=[1.3, 1.38, 0.42, 0.7], keep=AB_KEEP, sfx=["fingerwalk4"], p=dict(walk=[0.22, 0.3])),
        dict(scene="airbed", text="Every Christmas, Grandma's fingers walk up my arm. Santa came.", cam=[1.6, 1.75, 0.2, 0.5], sfx=["fingerwalk4"], p=dict()),
        dict(scene="airbed", text="Five fifty-eight. Two fingers start at my wrist.", cam=[1.7, 1.85, 0.26, 0.8], sfx=["fingerwalk4"], p=dict(walk=[0.0, 0.14])),
        dict(scene="airbed", text="But Grandma's hands are on her chest.", cam=[2.0, 2.15, 0.42, 0.62], sfx=["snore"], p=dict(walk=0.16)),
        dict(scene="airbed", text="Past my elbow... my shoulder...", cam=[1.3, 1.45, 0.55, 0.82], sfx=["fingerwalk"], p=dict(walk=[0.3, 0.78])),
        dict(scene="airbed", text="Too many knuckles... on my neck.", cam=[1.4, 1.6, 0.74, 0.86], flash=True, fx=["shake"], sfx=["sting", "cloth"],
             p=dict(walk=[0.82, 1.0], knuck=[0.3, 1.0], still=1, lamp=0.9)),
        dict(scene="airbed", say="Santa came, sweetheart. He's still here.", voice="grandma", muffle=True, cam=[1.15, 1.22, 0.5, 0.66], fx=["red"],
             p=dict(walk=1.0, knuck=1.0, lift=1.0, still=1, lamp=0.88)),
        dict(scene="airbed", text="And Grandma's snoring just stopped.", cam=[2.0, 2.1, 0.3, 0.62], fx=["red"], p=dict(walk=1.0, knuck=1.0, lift=1.0, still=1, lamp=0.86)),
        dict(scene="airbed", text="Peek... or play dead?", cam=[1.3, 1.36, 0.42, 0.7], keep=AB_KEEP, fx=["red"], p=dict(walk=0.28, knuck=0.5, lift=1.0, still=1), hold=0.4),
    ])

# 2026-12-23 09:29 run: Reel 65 "Snug as a Bug" (fresh Part 1, non-holiday, TIMESTAMP hook for formula rotation after three
# "asleep" hooks). Mom's tuck-in ritual (quilt tucked under your feet, three pats, "snug as a bug"). After a nightmare she's sleeping
# in your bed: her arm across your chest + her other hand on your shoulder = proof in frame 1. 3:10 the quilt pulls tight, three pats
# on your feet. FLASH (~60% of words): grey fingers tucking the corners; a flat face over the footboard says Mom's line. Her arm
# tightens. New scene `tuckbed` (star projector = one cyan source, stars turning over walls + quilt), new sfx `pat3`.
TB_KEEP = (300, 780, 640, 1440)   # feet + footboard corners + Mom's hand
SNUG = dict(
    slug="65-snug-bug", part=1, style="noir", title="Snug as a Bug", series="SNUG AS A BUG, PART 1", amb="bedroom", amb_map=True, end=3.0,
    choice=(("KICK FREE", "kick"), ("HOLD STILL", "still")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment kick free, or hold still. Follow for Part 2.",
    shots=[
        dict(scene="tuckbed", hook="At 3:10, Mom's holding you. But something's tucking your feet.", card="MOM'S HOLDING YOU. WHO'S TUCKING?",
             cam=[1.3, 1.38, 0.5, 0.66], keep=TB_KEEP, sfx=["cloth"], p=dict(tuck=[0.35, 0.6])),
        dict(scene="tuckbed", text="Every night, Mom tucks my feet in. Three pats. Snug as a bug.", cam=[1.45, 1.55, 0.64, 0.46], sfx=["pat3_slow"], p=dict()),
        dict(scene="tuckbed", text="Three ten. My blanket pulls tight.", cam=[1.8, 1.95, 0.5, 0.56], sfx=["cloth"], p=dict(tuck=[0.0, 0.7], lamp=0.9)),
        dict(scene="tuckbed", text="Three pats... on my feet.", cam=[1.55, 1.68, 0.5, 0.5], sfx=["pat3"], p=dict(pat=1, tuck=0.7, lamp=0.88)),
        dict(scene="tuckbed", text="But both of Mom's hands are on me.", cam=[1.5, 1.65, 0.68, 0.88], p=dict(tuck=0.7, lamp=0.88)),
        dict(scene="tuckbed", text="Grey fingers... tucking the corners.", cam=[1.7, 1.9, 0.5, 0.53], flash=True, fx=["shake"], sfx=["sting", "cloth"],
             p=dict(tuck=[0.7, 1.0], lamp=0.85, still=1)),
        dict(scene="tuckbed", say="Snug as a bug, baby. Now you can't kick.", voice="mom", cam=[1.6, 1.75, 0.5, 0.47], fx=["red"],
             p=dict(tuck=1.0, face=[0.2, 1.0], lamp=0.85, still=1)),
        dict(scene="tuckbed", text="And Mom's arm... just held me tighter.", cam=[1.6, 1.75, 0.62, 0.86], fx=["red"], p=dict(tuck=1.0, face=1.0, grip=[0.0, 1.0], lamp=0.85, still=1)),
        dict(scene="tuckbed", text="Kick free... or hold still?", cam=[1.3, 1.36, 0.5, 0.66], keep=TB_KEEP, fx=["red"], p=dict(tuck=1.0, face=1.0, grip=1.0, still=1), hold=0.4),
    ])

# 2026-12-23 11:29 run: Reel 66 "Hull Knock" (fresh Part 1, non-holiday, NEW location: Grandpa's fishing boat at anchor). Grandpa's
# ritual: two knocks on the hull by your bunk = "all's well", you knock back twice. He's asleep in his chair at the wheel, in frame
# through the hatch (proof). 2 AM: two knocks... from below the waterline. FLASH (~59% of words): a grey fist knocking on the
# half-submerged porthole; a face under the water says Grandpa's line (muffled); the boat lists toward it. New scene `hullbunk`
# (moonlit porthole half under water = one source, caustics on the planks, the boat rocks), new amb `harbor`, sfx `hull_knock`.
HB_KEEP = (44, 360, 714, 1004)    # porthole (fist) + Grandpa in the hatch
HULL = dict(
    slug="66-hull-knock", part=1, style="noir", title="Hull Knock", series="HULL KNOCK, PART 1", amb="harbor", amb_map=True, end=3.0,
    choice=(("KNOCK BACK", "knock"), ("WAKE GRANDPA", "wake")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment knock back, or wake Grandpa. Follow for Part 2.",
    shots=[
        dict(scene="hullbunk", hook="Don't knock back. Grandpa's asleep, but something underwater is knocking.", card="GRANDPA'S ASLEEP. WHO'S KNOCKING?",
             cam=[1.3, 1.34, 0.45, 0.385], keep=HB_KEEP, sfx=["hull_knock"], p=dict(hand=1, knuck=1)),
        dict(scene="hullbunk", text="Every night on his boat, Grandpa knocks twice. All's well. I knock back.", cam=[1.5, 1.6, 0.3, 0.68], sfx=["hull_knock_up"], p=dict(fist=1, knock=1)),
        dict(scene="hullbunk", text="Tonight he's asleep at the wheel.", cam=[1.9, 2.0, 0.66, 0.27], p=dict()),
        dict(scene="hullbunk", text="Two in the morning. Two knocks... below the waterline.", cam=[1.7, 1.85, 0.27, 0.55], sfx=["hull_knock"], p=dict(knock=1, hand=[0.0, 0.35], lamp=0.92)),
        dict(scene="hullbunk", text="A grey fist... on the glass.", cam=[2.1, 2.3, 0.25, 0.54], flash=True, fx=["shake"], sfx=["sting", "hull_knock"],
             p=dict(hand=1, knuck=1, lamp=0.88, still=1)),
        dict(scene="hullbunk", say="All's well, kiddo. Knock back.", voice="grandpa", muffle=True, cam=[1.9, 2.05, 0.25, 0.56], fx=["red"],
             p=dict(hand=1, face=[0.1, 1.0], lamp=0.88, still=1)),
        dict(scene="hullbunk", text="And Grandpa hasn't moved.", cam=[1.8, 1.9, 0.66, 0.27], fx=["red"], p=dict(hand=1, face=1, still=1, lamp=0.88)),
        dict(scene="hullbunk", text="Then the whole boat... leaned in.", cam=[1.45, 1.55, 0.4, 0.5], fx=["red", "shake"], sfx=["creak"], p=dict(hand=1, face=1, tilt=[0.0, 1.0], still=1, lamp=0.86)),
        dict(scene="hullbunk", text="Do I knock back... or wake Grandpa?", cam=[1.3, 1.34, 0.45, 0.385], keep=HB_KEEP, fx=["red"], p=dict(hand=1, face=1, tilt=1.0, still=1), hold=0.4),
    ])

# 2026-12-23 12:29 run: Reel 67 "Treehouse Bell" (fresh Part 1, non-holiday, NEW location: a backyard treehouse on a winter night).
# Mom's ritual: she yanks the pulley rope twice from the yard, the brass bell rings twice, and the basket comes up with cocoa.
# Mom's at work (car-shaped dry patch in the snowy driveway = proof). 2 AM: two rings. Your little brother Max grabs your sleeve.
# The rope pulls tight. FLASH (~56% of words): long grey fingers climbing the rope; a face over the sill says Mom's line (muffled);
# Max rings back (the thing the hook told you not to do); it climbs faster. Vote CUT THE ROPE / HIDE. Hook formula dont-away (93.8).
# New scene `treehouse` (Leo's flashlight = one source), new amb `treehouse`, sfx `rope_bell2`.
TH_KEEP = (300, 400, 640, 1040)    # bell + the climbing hands at the sill
TREE = dict(
    slug="67-treehouse-bell", part=1, style="noir", title="Treehouse Bell", series="TREEHOUSE BELL, PART 1", amb="treehouse", amb_map=True, end=3.0,
    choice=(("CUT THE ROPE", "cut"), ("HIDE", "hide")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment cut the rope, or hide. Follow for Part 2.",
    shots=[
        dict(scene="treehouse", hook="Don't ring back. Mom's at work, but your treehouse bell rang twice.", card="MOM'S AT WORK. WHO'S RINGING?",
             cam=[1.3, 1.36, 0.5, 0.56], keep=TH_KEEP, sfx=["rope_bell2"], p=dict(ring=1, climb=0.8, aim=1, taut=1)),
        dict(scene="treehouse", text="Two rings means Mom's cocoa.", cam=[1.55, 1.65, 0.56, 0.5], sfx=["rope_bell2"], p=dict(ring=1, basket=[0.3, 1.0])),
        dict(scene="treehouse", text="My little brother Max grabs my sleeve.", cam=[1.6, 1.7, 0.66, 0.72], p=dict(grab=[0.0, 1.0], aim=0.1)),
        dict(scene="treehouse", text="Her car is gone.", cam=[2.2, 2.35, 0.4, 0.58], p=dict(aim=0.1)),
        dict(scene="treehouse", text="Then the rope pulls tight...", cam=[1.6, 1.75, 0.55, 0.52], sfx=["creak"], p=dict(taut=[0.0, 1.0], basket=[1.0, 0.0], aim=[0.1, 0.9], lamp=0.95)),
        dict(scene="treehouse", text="Grey fingers... climbing the rope.", cam=[1.9, 2.1, 0.52, 0.55], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(taut=1, climb=[0.35, 0.75], aim=1, still=1, lamp=0.92)),
        dict(scene="treehouse", say="Cocoa's ready, sweetie. Ring back.", voice="mom", muffle=True, cam=[1.9, 2.05, 0.42, 0.6], fx=["red"],
             p=dict(taut=1, climb=0.75, face=[0.1, 1.0], aim=1, still=1, lamp=0.9)),
        dict(scene="treehouse", text="And Max... rang back.", cam=[1.45, 1.55, 0.62, 0.45], fx=["red", "shake"], sfx=["rope_bell2"], p=dict(taut=1, climb=0.75, face=1, aim=1, pull=[0.2, 1.0], ring=1)),
        dict(scene="treehouse", text="Now it's climbing faster.", cam=[1.7, 1.85, 0.5, 0.55], fx=["red"], sfx=["creak"], p=dict(taut=1, climb=[0.75, 1.0], face=1, aim=1, fast=1, still=1)),
        dict(scene="treehouse", text="Do I cut the rope... or hide?", cam=[1.3, 1.36, 0.5, 0.56], keep=TH_KEEP, fx=["red"], p=dict(taut=1, climb=1.0, face=1, aim=1, still=1), hold=0.4),
    ])

# 2026-12-23 15:29 run: Reel 68 "Skylight" (fresh Part 1, non-holiday, NEW location: an attic bedroom with a snowed-over skylight).
# Dad's ritual: every snow night he climbs out, brushes your skylight clear, then taps the glass twice = goodnight. Tonight you're sick,
# so Dad is IN your armchair (visible proof, in frame the whole time). 3 AM: two taps on the snowed-over glass. FLASH (~60% of words):
# a long grey hand wiping a circle. Dad looks up and whispers "That's not me." Then a face presses to the glass. Vote PULL THE BLIND /
# RUN. Hook dont-other 85.6 (not an "asleep" hook, per plan). New scene `skylight` (the moon through the glass = one source; the room
# lights up as the snow is wiped off), sfx `snow_wipe`, amb winterwin.
SK_KEEP = (230, 240, 860, 1000)    # the skylight + Dad's face in the chair
SKY = dict(
    slug="68-skylight", part=1, style="noir", title="Skylight", series="SKYLIGHT, PART 1", amb="winterwin", amb_map=True, end=3.0,
    choice=(("PULL THE BLIND", "blind"), ("RUN", "run")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment pull the blind, or run. Follow for Part 2.",
    shots=[
        dict(scene="skylight", hook="Don't look up. Dad's right here, but someone's wiping your skylight.", card="DAD'S HERE. WHO'S ON THE ROOF?",
             cam=[1.3, 1.36, 0.6, 0.31], keep=SK_KEEP, sfx=["snow_wipe"], p=dict(clear=[0.55, 0.75], wipe=1, dadlook=1, still=1)),
        dict(scene="skylight", text="Every snow night, Dad brushes my skylight clear.", cam=[1.6, 1.7, 0.5, 0.27], sfx=["snow_swish"], p=dict(brush=[0.1, 0.9])),
        dict(scene="skylight", text="Then two taps. Goodnight.", cam=[2.1, 2.2, 0.55, 0.33], sfx=["tap_glass"], p=dict(brush=1, glove=1)),
        dict(scene="skylight", text="Tonight I'm sick, so he's in my chair.", cam=[1.55, 1.65, 0.62, 0.68], p=dict(lamp=0.9)),
        dict(scene="skylight", text="At three... two taps.", cam=[1.7, 1.85, 0.5, 0.28], sfx=["tap_glass"], p=dict(dent=1, lamp=0.9)),
        dict(scene="skylight", text="A grey hand... wiping a circle.", cam=[1.8, 2.0, 0.5, 0.28], flash=True, fx=["shake"], sfx=["sting", "snow_wipe"],
             p=dict(dent=1, clear=[0.05, 0.55], wipe=1, lamp=0.95)),
        dict(scene="skylight", say="That's not me.", voice="dad", cam=[1.9, 2.05, 0.75, 0.6], fx=["red"], p=dict(clear=0.6, wipe=1, dadlook=[0.0, 1.0], still=1)),
        dict(scene="skylight", text="Then it pressed its face... to the glass.", cam=[1.6, 1.75, 0.5, 0.3], fx=["red", "shake"], sfx=["thud_glass"],
             p=dict(clear=[0.6, 0.8], wipe=1, face=[0.0, 1.0], dadlook=1, still=1)),
        dict(scene="skylight", text="Do I pull the blind... or run?", cam=[1.3, 1.36, 0.6, 0.31], keep=SK_KEEP, fx=["red"], p=dict(clear=0.8, wipe=1, face=1, dadlook=1, still=1), hold=0.4),
    ])

# 2026-12-23 16:29 run: Reel 69 "Last Chair" (fresh Part 1, non-holiday, NEW location: a night-skiing chairlift stopped halfway up).
# Dad's ritual: on the last chair of the night he pulls the safety bar down and taps your knee twice = safe. Tonight the lift stops
# halfway; both Dad's mittens stay on the bar (IN frame = proof); two taps on your knee anyway. FLASH: a long grey arm reaching up out
# of the trees. Dad: "Pull your feet up." It grabs your ski. Vote KICK / HOLD ON. Hook dont-other 85.6 (timestamp 78.7 alternate).
# New scene `chairlift` (sodium tower floodlight = one source, damped pendulum sway after the stop), sfx `lift_stop` + `knee_tap2`,
# amb `chairlift`.
CL_KEEP = (180, 560, 760, 1060)    # both riders' faces + the bar with Dad's mittens + your knee
LIFT = dict(
    slug="69-last-chair", part=1, style="noir", title="Last Chair", series="LAST CHAIR, PART 1", amb="chairlift", amb_map=True, end=3.0,
    choice=(("KICK", "kick"), ("HOLD ON", "hold")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment kick, or hold on. Follow for Part 2.",
    shots=[
        dict(scene="chairlift", hook="Don't look down. Dad's holding the bar, but something's tapping your knee.", card="DAD'S HOLDING THE BAR. WHO TAPPED?",
             cam=[1.3, 1.36, 0.45, 0.4], keep=CL_KEEP, sfx=["knee_tap2"], p=dict(bar=1, arm=1, tap=1, dadlook=1, still=1)),
        dict(scene="chairlift", text="Last chair up, Dad pulls the bar down,", cam=[1.5, 1.6, 0.5, 0.42], sfx=["lift_stop"], p=dict(bar=[0.0, 1.0])),
        dict(scene="chairlift", text="then taps my knee twice. Safe.", cam=[1.9, 2.0, 0.4, 0.55], sfx=["knee_tap2"], p=dict(bar=1, dadtap=1)),
        dict(scene="chairlift", text="Tonight it stopped halfway.", cam=[1.25, 1.35, 0.5, 0.45], sfx=["lift_stop"], p=dict(bar=1, stop=1)),
        dict(scene="chairlift", text="Dad's mittens never left the bar.", cam=[2.0, 2.1, 0.62, 0.52], p=dict(bar=1)),
        dict(scene="chairlift", text="Then... two taps. On my knee.", cam=[1.9, 2.05, 0.38, 0.58], sfx=["knee_tap2"], p=dict(bar=1, arm=[0.75, 1.0], tap=1, lamp=0.95)),
        dict(scene="chairlift", text="A grey arm... reaching up from the trees.", cam=[1.35, 1.5, 0.35, 0.72], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(bar=1, arm=[0.3, 1.0], lamp=0.95)),
        dict(scene="chairlift", say="Pull your feet up.", voice="dad", cam=[1.9, 2.05, 0.62, 0.42], fx=["red"], p=dict(bar=1, arm=1, dadlook=[0.0, 1.0], still=1)),
        dict(scene="chairlift", text="It grabbed my ski.", cam=[1.6, 1.75, 0.35, 0.7], fx=["red", "shake"], sfx=["lift_stop"], p=dict(bar=1, grab=[0.0, 1.0], kick=1, dadlook=1, still=1, stop=1)),
        dict(scene="chairlift", text="Do I kick... or hold on?", cam=[1.3, 1.36, 0.45, 0.4], keep=CL_KEEP, fx=["red"], p=dict(bar=1, arm=1, dadlook=1, still=1), hold=0.4),
    ])

# 2026-12-23 18:29 run: Reel 70 "Scoot Over" (fresh Part 1, non-holiday, NEW location: a pull-out couch in Grandma's basement).
# Sister ritual: every night Maya writes a word on my back with her finger and I guess it. Tonight she's texting, BOTH thumbs on her
# phone (IN frame = proof); a fingertip writes slow letters on my back anyway. FLASH: a long grey finger out of the crack between the
# couch cushions. Maya: "I'm not touching you." It wrote SCOOT OVER (the letters are visible as grooves in the flannel). Vote TELL
# MAYA / SCOOT OVER. Hook timestamp 83.0 (hookvariety OK; dont-other is weak and was used twice in a row). New scene `pullout`
# (the phone = the one light), new sfx `backwrite`.
PO_KEEP = (200, 560, 760, 1330)    # Maya's lit face + both thumbs on the phone + the letters on your back + the finger
SCOOT = dict(
    slug="70-scoot-over", part=1, style="noir", title="Scoot Over", series="SCOOT OVER, PART 1", amb="house", amb_map=True, end=3.0,
    choice=(("TELL MAYA", "tell"), ("SCOOT OVER", "scoot")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment tell Maya, or scoot over. Follow for Part 2.",
    shots=[
        dict(scene="pullout", hook="At 1:12, your sister's texting. But something's writing on your back.", card="SHE'S TEXTING. WHO'S WRITING?",
             cam=[1.3, 1.36, 0.5, 0.47], keep=PO_KEEP, sfx=["backwrite3"], p=dict(fing=1, write=[0.12, 0.3], type=1)),
        dict(scene="pullout", text="At Grandma's, Maya and I share the pull-out couch.", cam=[1.05, 1.12, 0.5, 0.52], p=dict(type=1)),
        dict(scene="pullout", text="Every night, she writes a word on my back.", cam=[1.45, 1.55, 0.45, 0.66], sfx=["backwrite"], p=dict(mwrite=[0.05, 1.0])),
        dict(scene="pullout", text="Tonight she's texting. Both thumbs on her phone.", cam=[2.1, 2.2, 0.62, 0.47], p=dict(type=1)),
        dict(scene="pullout", text="Then... slow letters, on my back.", cam=[1.8, 1.9, 0.4, 0.71], sfx=["backwrite"], p=dict(fing=[0.75, 1.0], write=[0.0, 0.25], lamp=0.95, type=1)),
        dict(scene="pullout", text="A grey finger... out of the couch cushions.", cam=[1.5, 1.62, 0.5, 0.84], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(fing=[0.35, 1.0], write=0.25, lamp=0.95)),
        dict(scene="pullout", say="I'm not touching you.", voice="sister", cam=[2.0, 2.1, 0.6, 0.45], fx=["red"], p=dict(fing=1, write=0.3, look=[0.0, 1.0], still=1)),
        dict(scene="pullout", text="It wrote... scoot over.", cam=[1.5, 1.62, 0.42, 0.72], fx=["red"], sfx=["backwrite"], p=dict(fing=1, write=[0.42, 1.0], look=1, still=1)),
        dict(scene="pullout", text="Do I tell Maya... or scoot over?", cam=[1.3, 1.36, 0.5, 0.47], keep=PO_KEEP, fx=["red"], p=dict(fing=1, write=1, look=1, still=1), hold=0.4),
    ])

# 2026-12-23 19:29 run: Reel 71 "Santa Can't Come" (fresh Part 1, CHRISTMAS EVE, NEW location: Grandma's guest bed under a string of
# old big-bulb lights). Mom's ritual: every Christmas Eve she taps my eyelids twice "so you can't peek at Santa". Tonight she fell
# asleep first, BOTH hands folded under her cheek (IN frame = proof). 11:58: two cold taps on my eyelids anyway. FLASH: a grey face
# peeking over the headboard behind the bulbs. Mom whispers with her eyes still shut: "Don't peek. That isn't Santa." Vote PEEK /
# KEEP THEM SHUT. Hook dont-asleep-but 85.6 (best-holding formula 38 %). New scene `xmasbed` (the bulbs = the one light), new sfx
# `eyelid_tap`.
XB_KEEP = (200, 640, 700, 1040)    # your face + the grey fingers on your lids + Mom's folded hands
XMASEVE = dict(
    slug="71-santa-cant-come", part=1, style="noir", title="Santa Can't Come", series="SANTA CAN'T COME, PART 1", amb="bedroom", amb_map=True, end=3.0,
    pron={"santa": "sˈæntə", "eyelids": "ˈIlˌɪdz"},
    choice=(("PEEK", "peek"), ("KEEP THEM SHUT", "shut")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment peek, or keep them shut. Follow for Part 2.",
    shots=[
        dict(scene="xmasbed", hook="Don't peek. Mom's asleep, but something's tapping your eyelids.", card="MOM'S ASLEEP. WHO'S TAPPING?",
             cam=[1.3, 1.34, 0.42, 0.36], keep=XB_KEEP, sfx=["eyelid_tap"], p=dict(reach=1, tap=1, squeeze=1)),
        dict(scene="xmasbed", text="Christmas Eve, in Grandma's guest bed.", cam=[1.05, 1.12, 0.5, 0.42], p=dict()),
        dict(scene="xmasbed", text="Every year, Mom taps my eyelids so I can't peek at Santa.", cam=[1.45, 1.55, 0.45, 0.55], sfx=["eyelid_tap"], p=dict(mtap=[0.0, 1.0])),
        dict(scene="xmasbed", text="Tonight she fell asleep first, hands under her cheek.", cam=[2.0, 2.1, 0.68, 0.5], p=dict()),
        dict(scene="xmasbed", text="At midnight... two cold taps, on my eyelids.", cam=[1.8, 1.9, 0.38, 0.56], sfx=["eyelid_tap"], p=dict(reach=[0.0, 1.0], tap=1, squeeze=[0, 1])),
        dict(scene="xmasbed", text="Over the headboard... a grey face.", cam=[1.5, 1.6, 0.52, 0.3], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(face=[0.2, 1.0], reach=1, squeeze=1, drop=[0, 1], lamp=0.9)),
        dict(scene="xmasbed", say="Don't peek. That isn't Santa.", voice="mom", cam=[1.9, 2.0, 0.68, 0.5], fx=["red"], p=dict(face=1, reach=1, squeeze=1, whisper=1, still=1, drop=1, lamp=0.9)),
        dict(scene="xmasbed", text="Its fingers are still on my eyes.", cam=[2.0, 2.15, 0.38, 0.56], fx=["red"], sfx=["eyelid_tap"], p=dict(face=1, reach=1, tap=1, squeeze=1, still=1, drop=1, lamp=0.9)),
        dict(scene="xmasbed", text="Do I peek... or keep them shut?", cam=[1.3, 1.34, 0.42, 0.36], keep=XB_KEEP, fx=["red"], p=dict(face=1, reach=1, tap=1, squeeze=1, still=1, drop=1), hold=0.4),
    ])

# 72 Head Count, Part 1 (2026-12-23 22:29 run, CHRISTMAS EVE): four cousins sleep in a row under Grandpa's tree; every year Grandpa
# counts us with a tap on the forehead. Tonight he's asleep first in his recliner, BOTH hands folded on his belly (IN frame = proof).
# 1:20: cold taps down the row, one, two, three... four lands on a fifth sleeping bag nobody brought... five on me. FLASH: inside the
# extra bag, a grey face. Grandpa whispers, eyes shut: "Stay still. It's choosing one." Vote PLAY DEAD / OPEN MY EYES.
# Hook dont-asleep-but 92.6. New scene `cousinrow` (tree lights = the one light), new sfx count_tapN / count_tapt.
CR_KEEP = (60, 400, 640, 1450)     # your face + the finger on your forehead + Grandpa's folded hands
HEADCOUNT = dict(
    slug="72-head-count", part=1, style="noir", title="Head Count", series="HEAD COUNT, PART 1", amb="house", amb_map=True, end=3.0,
    pron={"cousins": "kˈʌzᵊnz"},
    choice=(("PLAY DEAD", "dead"), ("OPEN MY EYES", "open")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment play dead, or open my eyes. Follow for Part 2.",
    shots=[
        dict(scene="cousinrow", hook="Don't move. Grandpa's asleep, but something counted five of us.", card="4 OF US. IT COUNTED 5.",
             cam=[1.3, 1.34, 0.4, 0.58], keep=CR_KEEP, sfx=["count_tapt"], p=dict(reach=1, count=4.6, tapt=1, squeeze=1)),
        dict(scene="cousinrow", text="Every Christmas Eve, Grandpa counts us cousins with a tap on the forehead.", cam=[1.02, 1.5, [0.5, 0.38], [0.5, 0.72]], p=dict(gtap=[0.0, 1.0])),
        dict(scene="cousinrow", text="Tonight he's asleep first, in his recliner.", cam=[2.0, 2.1, 0.22, 0.33], p=dict()),
        dict(scene="cousinrow", text="At one twenty... cold taps, down the row. One. Two. Three.", cam=[1.25, 1.32, 0.62, 0.52], sfx=["count_tap3"], p=dict(reach=1, count=[0.0, 3.0])),
        dict(scene="cousinrow", text="Four... on a bag nobody brought. A grey face.", cam=[1.8, 1.95, 0.42, 0.68], flash=True, fx=["shake"], sfx=["count_tap1", "sting"],
             p=dict(reach=1, count=[3.0, 4.0], face=[0.0, 1.0], drop=[0, 1], lamp=0.85)),
        dict(scene="cousinrow", text="Then my forehead... Five.", cam=[1.6, 1.7, 0.3, 0.78], fx=["red"], sfx=["count_tap1"], p=dict(reach=1, count=[4.0, 5.0], face=1, squeeze=[0, 1], drop=1, lamp=0.85)),
        dict(scene="cousinrow", say="Stay still. It's choosing one.", voice="grandpa", cam=[1.9, 2.0, 0.22, 0.33], fx=["red"], p=dict(face=1, reach=1, count=4.6, squeeze=1, whisper=1, still=1, drop=1, lamp=0.85)),
        dict(scene="cousinrow", text="Do I play dead... or open my eyes?", cam=[1.3, 1.34, 0.4, 0.58], keep=CR_KEEP, fx=["red"], sfx=["count_tapt"], p=dict(face=1, reach=1, count=4.6, tapt=1, squeeze=1, still=1, drop=1, lamp=0.85), hold=0.4),
    ])

# 73 Still On?, Part 1 (2026-12-23 23:29 run, fresh Part 1, NON-holiday winter, NEW location: a toboggan pulled home through the woods
# at night). Dad's ritual: every hundred steps he reaches back and taps my boot twice ("Still on?"). Tonight he's carrying my sleeping
# little sister piggyback, BOTH red mittens under her knees (IN frame = proof). Halfway home: two taps on my boot anyway. FLASH: a grey
# face beside the sled, its hand on the rail. Dad, without turning: "Don't look back. It's been pushing since Grandma's." Vote JUMP OFF
# / STAY ON. Hook only-knows 78.6 (formula rotation: the last 4 were dont-other/dont-asleep-but). New scene `sledpath` (the sled's
# lantern = the one light), new sfx `boot_tapt`, new amb `snowpath` (Dad's crunching steps on noir.SL_STEP).
SL_KEEP = (300, 600, 640, 1300)    # Dad's two red mittens + your boots + the grey fingers
SLED = dict(
    slug="73-still-on", part=1, style="noir", title="Still On?", series="STILL ON?, PART 1", amb="snowpath", amb_map=True, end=3.0,
    choice=(("JUMP OFF", "jump"), ("STAY ON", "stay")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment jump off, or stay on. Follow for Part 2.",
    shots=[
        dict(scene="sledpath", hook="Don't look back. Dad's arms are full, but someone tapped your boot twice.", card="HIS ARMS ARE FULL. WHO TAPPED?",
             cam=[1.3, 1.34, 0.47, 0.58], keep=SL_KEEP, sfx=["boot_tapt"], p=dict(reach=1, tap=1)),
        dict(scene="sledpath", text="Dad pulls me home from Grandma's on the sled.", cam=[1.02, 1.12, 0.5, 0.5], p=dict()),
        dict(scene="sledpath", text="Every hundred steps, he taps my boot twice. Still on?", cam=[1.45, 1.55, 0.55, 0.68], sfx=["boot_tapt"], p=dict(mtap=[0.0, 1.0])),
        dict(scene="sledpath", text="Tonight he's carrying my sleeping sister. Both arms.", cam=[2.0, 2.1, 0.5, 0.3], p=dict()),
        dict(scene="sledpath", text="Two taps on my boot... A grey face.", cam=[1.7, 1.85, 0.2, 0.72], flash=True, fx=["shake"], sfx=["boot_tapt", "sting"],
             p=dict(reach=[0.6, 1.0], tap=1, grab=[0.3, 1.0], face=[0.0, 1.0], lamp=0.9)),
        dict(scene="sledpath", say="Don't look back. It's been pushing since Grandma's.", voice="dad", cam=[1.9, 2.0, 0.5, 0.3], fx=["red"], p=dict(reach=1, grab=1, face=1, whisper=[0.0, 1.0], still=1, lamp=0.9)),
        dict(scene="sledpath", text="Do I jump off... or stay on?", cam=[1.3, 1.34, 0.47, 0.58], keep=SL_KEEP, fx=["red"], sfx=["boot_tapt"], p=dict(reach=1, tap=1, grab=1, still=1, lamp=0.9), hold=0.4),
    ])

# 73 Still On?, Part 2 (2026-12-24 23:29 run). Part 1 reached 504 IG views at ~9 h = 3.2x the median of the last 10 (160) with
# 56% hold -> due Part 2 (rule: 2x median). Vote STAY ON 1 (@official.korry: "stay on and act like you don't notice"), so you stay
# on and pretend. Dad walks faster, never turns. NEW sledpath params seyes / smile / wave: your sleeping sister's eyes open on his
# shoulder, she looks PAST you (behind the sled) and waves (FLASH ~58%: the grey face beside you). She: "Hi, Grandma!" Dad, not
# turning: "Don't wave back. We left Grandma on her porch." Vote WAVE BACK / JUMP OFF. Hook dont-other 85.6 (alts: only-knows 80.0,
# other 78.7). Last shot = hook frame (loop).
SL2_KEEP = (280, 340, 660, 1300)   # sister's face + waving mitten, Dad's red mittens, your boots + the grey hand
SLED2 = dict(
    slug="73-still-on", part=2, style="noir", title="Still On?, Part 2", series="STILL ON?, PART 2", amb="snowpath", amb_map=True, end=3.0,
    choice=(("WAVE BACK", "wave"), ("JUMP OFF", "jump")), ask_foot="THE WINNER DECIDES PART 3",
    outro="Comment wave back, or jump off. Follow for Part 3.",
    shots=[
        dict(scene="sledpath", hook="Don't wave back. Dad's carrying your sister, but she's waving behind you.", card="SHE'S AWAKE. WHO'S BEHIND YOU?",
             cam=[1.3, 1.34, 0.47, 0.5], keep=SL2_KEEP, sfx=["boot_tapt"], p=dict(seyes=1, smile=1, wave=1, reach=1, tap=1, grab=1)),
        dict(scene="sledpath", text="So I stayed on. I acted like I didn't notice.", cam=[1.02, 1.12, 0.5, 0.5], p=dict(reach=1, grab=1, still=1)),
        dict(scene="sledpath", text="Every hundred steps... two taps. Still on?", cam=[1.45, 1.55, 0.3, 0.68], sfx=["boot_tapt"], p=dict(reach=1, tap=1, grab=1, still=1)),
        dict(scene="sledpath", text="Dad never turned around. He just walked faster.", cam=[2.0, 2.1, 0.45, 0.3], p=dict(reach=1, grab=1, still=1)),
        dict(scene="sledpath", text="Then my sister's eyes opened, on his shoulder.", cam=[2.4, 2.5, 0.37, 0.23], p=dict(seyes=[0.0, 1.0], reach=1, grab=1, still=1)),
        dict(scene="sledpath", text="She looked right past me... and waved.", cam=[1.35, 1.5, 0.35, 0.45], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(seyes=1, smile=[0.0, 1.0], wave=[0.0, 1.0], face=[0.0, 1.0], reach=1, grab=1, still=1, lamp=0.9)),
        dict(scene="sledpath", say="Hi, Grandma!", voice="sister", cam=[2.3, 2.4, 0.37, 0.23], fx=["red"], p=dict(seyes=1, smile=1, wave=1, face=1, reach=1, grab=1, still=1, lamp=0.9)),
        dict(scene="sledpath", say="Don't wave back. We left Grandma on her porch.", voice="dad", cam=[1.9, 2.0, 0.45, 0.3], fx=["red"],
             p=dict(seyes=1, smile=1, wave=1, face=1, reach=1, grab=1, whisper=[0.0, 1.0], still=1, lamp=0.9)),
        dict(scene="sledpath", text="Do I wave back... or jump off now?", cam=[1.3, 1.34, 0.47, 0.5], keep=SL2_KEEP, fx=["red"], sfx=["boot_tapt"],
             p=dict(seyes=1, smile=1, wave=1, reach=1, tap=1, grab=1, face=1, whisper=1, still=1, lamp=0.9), hold=0.4),
    ])

# 73 Still On?, Part 3 (2026-12-25 06:29 run, PREPPED: score + stills + voice check; render once the backlog is <= 2). Part 2 reached
# 488 IG views at 4 h (x3.39 pace, 2x median bar 277) -> due Part 3. No vote visible yet (comment cache 23 h old) -> JUMP OFF (the
# active choice, as with PEEK / OPEN MY EYES). You roll off into the snow; the sled keeps going; Dad never looks back; he calls the
# ritual "Still on?" and from your empty seat YOUR OWN voice answers (FLASH ~55%: the grey thing sits up in your seat wearing your
# blue mittens and turns its face back at you); two cold taps on your boot, out here in the snow. Vote SCREAM / CHASE IT.
# NEW sledpath Part 3 view: off / far / rider / rturn (noir._sprite draws Dad + sled small down the path). Voice kind "mimic".
SL3_KEEP = (380, 700, 520, 1330)    # the rider's turned face + your boots in the snow
SLED3_JUMP = dict(   # superseded by the WAVE BACK vote (kept for reference, not in STORIES)

    slug="73-still-on", part=3, style="noir", title="Still On?, Part 3", series="STILL ON?, PART 3", amb="snowpath", amb_map=True, end=3.0,
    choice=(("SCREAM", "scream"), ("CHASE IT", "chase")), ask_foot="THE WINNER DECIDES PART 4",
    outro="Comment scream, or chase it. Follow for Part 4.",
    shots=[
        dict(scene="sledpath", hook="Don't shout. You jumped off, but something answered Dad for you.", card="YOU JUMPED. WHO ANSWERED?",
             cam=[1.9, 1.96, 0.52, 0.6], keep=SL3_KEEP, sfx=["boot_tapt"], p=dict(seyes=1, smile=1, off=1, rider=1, rturn=1, reach=1, tap=1, still=1)),
        dict(scene="sledpath", text="So I jumped. I rolled off into the snow.", cam=[1.02, 1.1, 0.5, 0.55], p=dict(seyes=1, smile=1, off=1, far=[0.0, 0.15])),
        dict(scene="sledpath", text="The sled kept going. Dad never looked back.", cam=[1.5, 1.6, 0.52, 0.55], p=dict(seyes=1, smile=1, off=1, far=[0.15, 0.3])),
        dict(scene="sledpath", say="Still on?", voice="dad", cam=[1.8, 1.9, 0.52, 0.48], p=dict(seyes=1, smile=1, off=1, far=0.3)),
        dict(scene="sledpath", text="And from my empty seat... my own voice answered.", cam=[1.7, 1.85, 0.52, 0.55], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(seyes=1, smile=1, off=1, far=0.3, rider=[0.0, 1.0], rturn=[0.4, 1.0], lamp=0.9)),
        dict(scene="sledpath", say="Still on, Daddy.", voice="mimic", cam=[2.0, 2.1, 0.52, 0.55], fx=["red"], p=dict(seyes=1, smile=1, off=1, far=0.3, rider=1, rturn=1, lamp=0.9)),
        dict(scene="sledpath", text="The lantern got smaller... then two cold taps, on my boot.", cam=[1.3, 1.4, 0.45, 0.7], sfx=["boot_tapt"],
             p=dict(seyes=1, smile=1, off=1, far=[0.3, 0.6], rider=1, rturn=1, reach=[0.0, 1.0], tap=1, still=1, lamp=0.9)),
        dict(scene="sledpath", text="Do I scream for Dad... or chase the sled?", cam=[1.9, 1.96, 0.52, 0.6], keep=SL3_KEEP, fx=["red"], sfx=["boot_tapt"],
             p=dict(seyes=1, smile=1, off=1, rider=1, rturn=1, reach=1, tap=1, still=1, lamp=0.9), hold=0.4),
    ])

# 2026-12-25 09:29 run: the first Part 2 vote is WAVE BACK (@official.korry), so Part 3 follows WAVE BACK (JUMP OFF version kept above as
# SLED3_JUMP). You wave back with one blue mitten; the grey face smiles too wide and lets go of the rail; the taps stop; a hundred quiet
# steps; then the sled gets heavier. Dad stops, doesn't turn: "Why is the sled heavier?" FLASH ~58%: two grey arms come round your waist
# from behind, fingers laced. In Grandma's voice, at your ear: "Scoot over, sweetheart." Vote JUMP OFF / TELL DAD. Last shot = hook (loop).
# NEW sledpath params mwave / fsmile / hug.
SL3W_KEEP = (140, 1150, 760, 1600)   # the grey arms laced round your waist + your boots
SLED3 = dict(
    slug="73-still-on", part=3, style="noir", title="Still On?, Part 3", series="STILL ON?, PART 3", amb="snowpath", amb_map=True, end=3.0,
    choice=(("JUMP OFF", "jump"), ("TELL DAD", "tell")), ask_foot="THE WINNER DECIDES PART 4",
    outro="Comment jump off, or tell Dad. Follow for Part 4.",
    shots=[
        dict(scene="sledpath", hook="Don't scream. Dad's arms are full, but something's hugging you from behind.", card="HIS ARMS ARE FULL. WHO'S HUGGING?",
             cam=[1.35, 1.4, 0.5, 0.72], keep=SL3W_KEEP, p=dict(seyes=1, smile=1, wave=1, face=1, fsmile=1, hug=1, stop=1, still=1, lamp=0.9)),
        dict(scene="sledpath", text="So I waved back. Just a little.", cam=[1.02, 1.12, 0.55, 0.55], p=dict(seyes=1, smile=1, wave=1, face=1, grab=1, reach=1, mwave=[0.0, 1.0], still=1)),
        dict(scene="sledpath", text="The grey face smiled... and let go of the sled.", cam=[1.5, 1.6, 0.25, 0.68], p=dict(seyes=1, smile=1, face=1, fsmile=[0.0, 1.0], grab=[1.0, 0.0], reach=[1.0, 0.0], still=1)),
        dict(scene="sledpath", text="Then the sled got heavier.", cam=[1.6, 1.7, 0.5, 0.62], fx=["shake"], p=dict(seyes=1, smile=1, stop=[0.0, 1.0], still=1)),
        dict(scene="sledpath", text="Two grey arms... wrapped around my waist.", cam=[1.35, 1.45, 0.5, 0.75], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(seyes=1, smile=1, stop=1, hug=[0.0, 1.0], face=1, fsmile=1, still=1, lamp=0.9)),
        dict(scene="sledpath", say="Why is the sled heavier?", voice="dad", cam=[1.9, 2.0, 0.45, 0.3], fx=["red"], p=dict(seyes=1, smile=1, stop=1, whisper=[0.0, 0.6], hug=1, face=1, fsmile=1, still=1, lamp=0.9)),
        dict(scene="sledpath", say="Scoot over, sweetheart.", voice="grandma", cam=[1.5, 1.6, 0.3, 0.68], fx=["red"], p=dict(seyes=1, smile=1, stop=1, whisper=0.6, hug=1, face=1, fsmile=1, still=1, lamp=0.9)),
        dict(scene="sledpath", text="Do I jump off... or tell Dad?", cam=[1.35, 1.4, 0.5, 0.72], keep=SL3W_KEEP, fx=["red"],
             p=dict(seyes=1, smile=1, wave=1, face=1, fsmile=1, hug=1, stop=1, whisper=0.6, still=1, lamp=0.9), hold=0.4),
    ])

# 2026-12-25 12:29 run: Part 4 PREP, TELL DAD branch (no P3 votes yet; if JUMP OFF wins, rewrite before render). You tell Dad
# something's hugging you. Dad stops and, for the first time in the series, turns round (dturn): lantern-lit face, eyes going UP,
# over you. FLASH ~50%: the grey face rises above your head (rise). Dad, who never sounded scared: "Mom... you said you'd stay on the
# porch." Grandma's voice above you: "I wanted a ride, sweetheart." Vote LET HER RIDE / PUSH HER OFF. Last shot = hook (loop).
# NEW sledpath params dturn / rise. In STORIES for stills + dry runs; render with ONLY=73-still-on PART=4 once backlog < 2.
SL4_KEEP = (300, 330, 640, 520)    # Dad's turned face
SLED4 = dict(
    slug="73-still-on", part=4, style="noir", title="Still On?, Part 4", series="STILL ON?, PART 4", amb="snowpath", amb_map=True, end=3.0,
    choice=(("LET HER RIDE", "ride"), ("PUSH HER OFF", "push")), ask_foot="THE WINNER DECIDES PART 5",
    outro="Comment let her ride, or push her off. Follow for Part 5.",
    shots=[
        dict(scene="sledpath", hook="Don't look up. Dad's arms are full, but he's staring above you.", card="DAD TURNED. HE'S LOOKING ABOVE YOU", card_y=1250,
             cam=[1.32, 1.38, 0.45, 0.05], keep=SL4_KEEP, p=dict(seyes=1, dturn=1, stop=1, hug=1, face=1, rise=1, fsmile=1, still=1, lamp=0.9)),
        dict(scene="sledpath", text="So I told Dad. It's hugging me.", cam=[1.02, 1.12, 0.55, 0.55], p=dict(seyes=1, hug=1, face=1, fsmile=1, still=1)),
        dict(scene="sledpath", text="Dad stopped. For the first time... he turned around.", cam=[1.6, 1.75, 0.5, 0.32], fx=["shake"], p=dict(seyes=1, stop=[0.0, 1.0], dturn=[0.0, 1.0], hug=1, still=1)),
        dict(scene="sledpath", text="He didn't look at me. He looked above me.", cam=[1.25, 1.3, 0.5, 0.36], p=dict(seyes=1, stop=1, dturn=1, hug=1, still=1)),
        dict(scene="sledpath", text="The grey face... was right over my head.", cam=[1.3, 1.4, 0.3, 0.5], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(seyes=1, stop=1, dturn=1, hug=1, face=1, rise=[0.0, 1.0], fsmile=1, still=1, lamp=0.9)),
        dict(scene="sledpath", say="Mom... you said you'd stay on the porch.", voice="dad", cam=[1.9, 2.0, 0.52, 0.27], fx=["red"],
             p=dict(seyes=1, stop=1, dturn=1, hug=1, face=1, rise=1, fsmile=1, still=1, lamp=0.9)),
        dict(scene="sledpath", say="I wanted a ride, sweetheart.", voice="grandma", cam=[1.5, 1.6, 0.3, 0.5], fx=["red"],
             p=dict(seyes=1, stop=1, dturn=1, hug=1, face=1, rise=1, fsmile=1, still=1, lamp=0.9)),
        dict(scene="sledpath", text="Do I let her ride... or push her off?", cam=[1.32, 1.38, 0.45, 0.05], keep=SL4_KEEP, fx=["red"],
             p=dict(seyes=1, dturn=1, stop=1, hug=1, face=1, rise=1, fsmile=1, still=1, lamp=0.9), hold=0.4),
    ])

# 2026-12-25 19:29 run: Part 5 PREP, PUSH HER OFF branch (no P4 votes visible yet: IG comment cache ~9 h; P4 154 v at 2 h with a
# 35.5 s avg watch on a 31.9 s Reel). If LET HER RIDE wins, rewrite shots 1-4 before render. You shove the grey thing off with both
# mittens; it drops behind the sled; Dad says the ritual "Still on?"; from BEHIND the sled, low, Grandma's voice answers it ("I'm
# still on, sweetheart.") and two grey hands curl over both rails by your hips (FLASH ~55%), snow spraying up behind = it's being
# dragged. Dad, not turning again: "Don't look back. She does this every Christmas." Vote SAY SORRY / KICK FREE. Last shot = hook.
# NEW sledpath params push / grip / peek.
SL5_KEEP = (560, 1350, 900, 1600)  # the right grey hand on the rail + the peeking eyes
SLED5_PUSH = dict(
    slug="73-still-on", part=5, style="noir", title="Still On?, Part 5", series="STILL ON?, PART 5", amb="snowpath", amb_map=True, end=3.0,
    choice=(("SAY SORRY", "sorry"), ("KICK FREE", "kick")), ask_foot="THE WINNER DECIDES PART 6",
    outro="Comment say sorry, or kick free. Follow for Part 6.",
    shots=[
        dict(scene="sledpath", hook="Don't look back. You pushed her off, but she's still holding on.", card="YOU PUSHED HER. WHO'S HOLDING ON?",
             cam=[1.3, 1.34, 0.62, 0.9], keep=SL5_KEEP, p=dict(seyes=1, grip=1, peek=1, still=1, lamp=0.9)),
        dict(scene="sledpath", text="So I pushed her. Hard. With both hands.", cam=[1.02, 1.12, 0.45, 0.7], fx=["shake"],
             p=dict(seyes=1, push=[0.0, 1.0], hug=[1.0, 0.0], face=[1.0, 0.0], rise=1, fsmile=1, still=1)),
        dict(scene="sledpath", text="She fell into the snow. Dad pulled harder.", cam=[1.5, 1.6, 0.47, 0.35], p=dict(seyes=1, push=[1.0, 0.0])),
        dict(scene="sledpath", say="Still on?", voice="dad", cam=[1.9, 2.0, 0.47, 0.3], p=dict(seyes=1, whisper=[0.0, 0.5])),
        dict(scene="sledpath", text="Then two grey hands... came up over the sides.", cam=[1.25, 1.35, 0.5, 0.88], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(seyes=1, whisper=0.5, grip=[0.0, 1.0], still=1, lamp=0.9)),
        dict(scene="sledpath", say="I'm still on, sweetheart.", voice="grandma", cam=[1.45, 1.55, 0.7, 0.92], fx=["red"],
             p=dict(seyes=1, whisper=0.5, grip=1, peek=[0.0, 1.0], still=1, lamp=0.9)),
        dict(scene="sledpath", say="Don't look back. She does this every Christmas.", voice="dad", cam=[1.9, 2.0, 0.47, 0.3], fx=["red"],
             p=dict(seyes=1, whisper=[0.5, 1.0], grip=1, peek=1, still=1, lamp=0.9)),
        dict(scene="sledpath", text="Do I say sorry... or kick free?", cam=[1.3, 1.34, 0.62, 0.9], keep=SL5_KEEP, fx=["red"],
             p=dict(seyes=1, grip=1, peek=1, whisper=1, still=1, lamp=0.9), hold=0.4),
    ])

# 2026-12-25 21:29 run: P4 vote came in LET HER RIDE 1 / PUSH HER OFF 0 (@official.korry), so Part 5 is re-written on the RIDE
# branch (the PUSH render above stays as SLED5_PUSH, never posted). You let her ride; her arms get colder; Dad says "Still on?";
# the sled gets heavier and two MORE grey hands come up over the rails (grip) + a second face peeks over the back corner (peek), while
# Grandma still hugs you (hug/face/rise). Grandma: "I brought company, sweetheart." Dad, not turning: "Don't look back. Every one you
# let on brings one more." Vote LOOK BACK / STAY STILL. Hook 87.0 (alts 83.0 / 58.4 / 43.6). Last shot = hook framing.
SLED5 = dict(
    slug="73-still-on", part=5, style="noir", title="Still On?, Part 5", series="STILL ON?, PART 5", amb="snowpath", amb_map=True, end=3.0,
    choice=(("LOOK BACK", "look"), ("STAY STILL", "still")), ask_foot="THE WINNER DECIDES PART 6",
    outro="Comment look back, or stay still. Follow for Part 6.",
    shots=[
        dict(scene="sledpath", hook="Don't look back. You let her ride, but she brought someone.", card="SHE'S RIDING. WHOSE HANDS ARE THOSE?",
             cam=[1.3, 1.34, 0.62, 0.9], keep=SL5_KEEP, p=dict(seyes=1, hug=1, face=1, rise=1, fsmile=1, grip=1, peek=1, still=1, lamp=0.9)),
        dict(scene="sledpath", text="So I let her ride. I didn't move at all.", cam=[1.02, 1.12, 0.5, 0.6],
             p=dict(seyes=1, hug=1, face=1, rise=1, fsmile=1, still=1)),
        dict(scene="sledpath", text="Her arms got colder. Dad walked faster.", cam=[1.5, 1.6, 0.47, 0.35], p=dict(seyes=1, hug=1, face=1, rise=1, fsmile=1, still=1)),
        dict(scene="sledpath", say="Still on?", voice="dad", cam=[1.9, 2.0, 0.47, 0.3], p=dict(seyes=1, hug=1, whisper=[0.0, 0.5])),
        dict(scene="sledpath", text="Then the sled got heavier... and two more hands came up.", cam=[1.25, 1.35, 0.5, 0.88], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(seyes=1, whisper=0.5, hug=1, face=1, rise=1, fsmile=1, grip=[0.0, 1.0], still=1, lamp=0.9)),
        dict(scene="sledpath", say="I brought company, sweetheart.", voice="grandma", cam=[1.45, 1.55, 0.7, 0.92], fx=["red"],
             p=dict(seyes=1, whisper=0.5, hug=1, face=1, rise=1, fsmile=1, grip=1, peek=[0.0, 1.0], still=1, lamp=0.9)),
        dict(scene="sledpath", say="Don't look back. Every one you let on brings one more.", voice="dad", cam=[1.9, 2.0, 0.47, 0.3], fx=["red"],
             p=dict(seyes=1, whisper=[0.5, 1.0], hug=1, grip=1, peek=1, still=1, lamp=0.9)),
        dict(scene="sledpath", text="Do I look back... or stay still?", cam=[1.3, 1.34, 0.62, 0.9], keep=SL5_KEEP, fx=["red"],
             p=dict(seyes=1, hug=1, face=1, rise=1, fsmile=1, grip=1, peek=1, whisper=1, still=1, lamp=0.9), hold=0.4),
    ])

# 2026-12-26 02:29 run: Part 6 PREP, STAY STILL branch (P5 posted 02:31, no votes yet). If LOOK BACK wins, rewrite shots 2-3 (you
# look: the path behind is empty, the hands are only on the rails) and keep the porch reveal. You stay still; a porch light ahead
# (home?); it's GRANDMA's cabin, Dad walked us in a circle; the REAL Grandma on her steps in her nightgown with a lantern: "Why'd you
# come back? Who's that on your sled?"; the grey thing in my ear: "Tell her I'm you, sweetheart." Vote TELL HER / KEEP QUIET.
# NEW sledpath params porch / gma / gwave (noir._sl_porch). Last shot = hook framing.
SL6_KEEP = (300, 380, 780, 1350)   # porch + real Grandma above Dad's shoulder, the grey arms on my waist below
SLED6 = dict(
    slug="73-still-on", part=6, style="noir", title="Still On?, Part 6", series="STILL ON?, PART 6", amb="snowpath", amb_map=True, end=3.0,
    choice=(("TELL HER", "tell"), ("KEEP QUIET", "quiet")), ask_foot="THE WINNER DECIDES PART 7",
    outro="Comment tell her, or keep quiet. Follow for Part 7.",
    shots=[
        dict(scene="sledpath", hook="Don't move. Grandma's on her porch, but her arms are around you.", card="GRANDMA'S ON THE PORCH. WHO'S HUGGING?", card_y=900,
             cam=[1.3, 1.34, 0.5, 0.5], keep=SL6_KEEP, p=dict(seyes=1, hug=1, face=1, rise=1, fsmile=1, grip=1, still=1, porch=1, gma=1, gwave=1, stop=1, lamp=0.9)),
        dict(scene="sledpath", text="So I stayed still. All four hands stayed on.", cam=[1.02, 1.12, 0.5, 0.6],
             p=dict(seyes=1, hug=1, face=1, rise=1, fsmile=1, grip=1, still=1, porch=0.25)),
        dict(scene="sledpath", text="Then a porch light, up ahead. Home.", cam=[1.5, 1.62, 0.5, 0.3], p=dict(seyes=1, hug=1, grip=1, still=1, porch=[0.25, 0.85])),
        dict(scene="sledpath", text="Except it wasn't our house... it was Grandma's.", cam=[1.6, 1.72, 0.55, 0.3], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(seyes=1, hug=1, grip=1, still=1, porch=0.95, gma=[0.0, 1.0], stop=1, lamp=0.9)),
        dict(scene="sledpath", text="Dad had walked us in a circle.", cam=[1.25, 1.32, 0.5, 0.4], p=dict(seyes=1, hug=1, face=1, rise=1, fsmile=1, grip=1, still=1, porch=1, gma=1, stop=1)),
        dict(scene="sledpath", say="Why'd you come back? Who's that on your sled?", voice="grandma", cam=[1.75, 1.85, 0.6, 0.3],
             p=dict(seyes=1, hug=1, grip=1, still=1, porch=1, gma=1, gwave=[0.0, 1.0], stop=1)),
        dict(scene="sledpath", say="Tell her I'm you, sweetheart.", voice="grandma", cam=[1.45, 1.55, 0.7, 0.85], fx=["red"],
             p=dict(seyes=1, whisper=0.5, hug=1, face=1, rise=1, fsmile=1, grip=1, still=1, porch=1, gma=1, gwave=1, stop=1, lamp=0.9)),
        dict(scene="sledpath", text="Do I tell her... or keep quiet?", cam=[1.3, 1.34, 0.5, 0.5], keep=SL6_KEEP, fx=["red"],
             p=dict(seyes=1, hug=1, face=1, rise=1, fsmile=1, grip=1, still=1, porch=1, gma=1, gwave=1, stop=1, lamp=0.9), hold=0.4),
    ])

# 2026-12-26 08:29 run: Part 7 PREP, KEEP QUIET branch (P6 posted 08:31, no votes yet; the audience has picked the play-along option
# every time). If TELL HER wins: rewrite shots 1-2 ("Grandma, it's not me on the sled!" in the narrator's voice; she lifts the lantern
# anyway) and keep the mimic reveal + "Which one of you is mine?". You keep quiet; Grandma lifts her lantern and squints at the sled;
# FLASH: the grey face beside you isn't grey anymore: your hat, your cheeks, your face (NEW sledpath param mimic); Grandma: "Which one
# of you is mine?"; it whispers in YOUR voice (mimic): "Don't say anything. She'll pick me." Vote RUN TO HER / SAY MY NAME.
SL7_KEEP = (90, 320, 760, 1350)    # the mimic face (your hat) at left + Grandma's lantern up on the porch + the arms on your waist
SLED7 = dict(
    slug="73-still-on", part=7, style="noir", title="Still On?, Part 7", series="STILL ON?, PART 7", amb="snowpath", amb_map=True, end=3.0,
    choice=(("RUN TO HER", "run"), ("SAY MY NAME", "name")), ask_foot="THE WINNER DECIDES PART 8",
    outro="Comment run to her, or say my name. Follow for Part 8.",
    shots=[
        dict(scene="sledpath", hook="Don't answer Grandma. The thing hugging you has your face.", card="IT HAS YOUR FACE NOW.", card_y=900,
             cam=[1.3, 1.32, 0.4, 0.45], keep=SL7_KEEP, p=dict(seyes=1, hug=1, face=1, rise=1, mimic=1, grip=1, still=1, porch=1, gma=1, gwave=1, stop=1, lamp=0.9)),
        dict(scene="sledpath", text="So I kept quiet. Not one word.", cam=[1.02, 1.12, 0.5, 0.6],
             p=dict(seyes=1, hug=1, face=1, rise=1, fsmile=1, grip=1, still=1, porch=1, gma=1, gwave=1, stop=1)),
        dict(scene="sledpath", text="Grandma lifted her lantern higher... and squinted at the sled.", cam=[1.6, 1.72, 0.62, 0.3],
             p=dict(seyes=1, hug=1, grip=1, still=1, porch=1, gma=1, gwave=[0.4, 1.0], stop=1)),
        dict(scene="sledpath", text="The grey face next to mine... wasn't grey anymore.", cam=[1.45, 1.55, 0.3, 0.42], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(seyes=1, hug=1, face=1, rise=1, mimic=[0.0, 1.0], grip=1, still=1, porch=1, gma=1, gwave=1, stop=1, lamp=0.9)),
        dict(scene="sledpath", text="It had my hat. My cheeks. My face.", cam=[1.7, 1.8, 0.25, 0.4],
             p=dict(seyes=1, hug=1, face=1, rise=1, mimic=1, grip=1, still=1, porch=1, gma=1, gwave=1, stop=1, lamp=0.9)),
        dict(scene="sledpath", say="Which one of you is mine?", voice="grandma", cam=[1.75, 1.85, 0.62, 0.3],
             p=dict(seyes=1, hug=1, grip=1, still=1, porch=1, gma=1, gwave=1, stop=1)),
        dict(scene="sledpath", say="Don't say anything. She'll pick me.", voice="mimic", cam=[1.45, 1.55, 0.3, 0.5], fx=["red"],
             p=dict(seyes=1, whisper=0.5, hug=1, face=1, rise=1, mimic=1, grip=1, still=1, porch=1, gma=1, gwave=1, stop=1, lamp=0.9)),
        dict(scene="sledpath", text="Do I run to her... or say my name?", cam=[1.3, 1.32, 0.4, 0.45], keep=SL7_KEEP, fx=["red"],
             p=dict(seyes=1, hug=1, face=1, rise=1, mimic=1, grip=1, still=1, porch=1, gma=1, gwave=1, stop=1, lamp=0.9), hold=0.4),
    ])

# 2026-12-26 10:29 run: TELL HER branch of Part 7, ready in case the P6 vote flips (not in STORIES). Swap with one line:
# replace SLED7 by SLED7_TELL in STORIES, and post captions/73-still-on-part7-tellher.txt (rename to 73-still-on-part7.txt).
# Hook 81.4 ("Don't answer Grandma" no longer true on this branch); shots 2-7 are SLED7's; shot 1 = I shout to Grandma in my own voice (the thing answers the same words a beat later in shot 4).
SLED7_TELL = dict(SLED7, shots=[dict(SLED7["shots"][0], hook="Grandma, it's me! But the thing hugging you has your face."),
    dict(scene="sledpath", text="So I yelled it. Grandma, it's me! I'm the real one!", cam=[1.02, 1.12, 0.5, 0.6],
         p=dict(seyes=1, hug=1, face=1, rise=1, fsmile=1, grip=1, still=1, porch=1, gma=1, gwave=1, stop=1)),
    ] + SLED7["shots"][2:])

# 74 Back Row, Part 1 (2026-12-24 00:29 run, fresh Part 1, CHRISTMAS EVE, NEW location: the back pew at a candlelight service).
# Mom's ritual: when the lights go out for the last carol, she squeezes my shoulder twice ("I'm here"). Tonight she's holding her
# candle AND the songbook, BOTH hands IN frame (proof). Two cold squeezes anyway... FLASH: a grey face rises behind the pew back.
# Mom, not turning: "Don't turn around. We're the back row." (nobody can be behind us). Vote TURN AROUND / KEEP SINGING.
# Hook dont-other 85.6 (formula rotation: last were timestamp/dont-asleep-but x2/only-knows). New scene `pew` (the candles = the
# one light), new sfx `shoulder_sq`, new amb `church`.
PW_KEEP = (180, 420, 760, 1120)    # Mom's face + candle + songbook, my face + the grey hand on my shoulder
BACKROW = dict(
    slug="74-back-row", part=1, style="noir", title="Back Row", series="BACK ROW, PART 1", amb="church", amb_map=True, end=3.0,
    choice=(("TURN AROUND", "turn"), ("KEEP SINGING", "sing")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment turn around, or keep singing. Follow for Part 2.",
    shots=[
        dict(scene="pew", hook="Don't turn around. Mom's singing, but something's squeezing your shoulder.", card="SHE'S SINGING. WHO'S SQUEEZING?",
             cam=[1.3, 1.34, 0.5, 0.52], keep=PW_KEEP, sfx=["shoulder_sq"], p=dict(reach=1, sq=1)),
        dict(scene="pew", text="Christmas Eve, the candlelight service. Back row.", cam=[1.02, 1.1, 0.5, 0.5], p=dict()),
        dict(scene="pew", text="When the lights go out, Mom squeezes my shoulder twice.", cam=[1.45, 1.55, 0.5, 0.52], sfx=["shoulder_sq"], p=dict(mtap=[0.0, 1.0])),
        dict(scene="pew", text="Tonight she's holding her candle and songbook. Both hands.", cam=[1.8, 1.9, 0.3, 0.5], p=dict()),
        dict(scene="pew", text="Two cold squeezes... and behind me, a grey face.", cam=[1.6, 1.75, 0.6, 0.42], flash=True, fx=["shake"], sfx=["shoulder_sq", "sting"],
             p=dict(reach=[0.0, 0.7], sq=1, face=[0.35, 1.0], drop=[0, 1], lamp=0.9)),
        dict(scene="pew", say="Don't turn around. There's no row behind us.", voice="mom", cam=[1.9, 2.0, 0.3, 0.4], fx=["red"], p=dict(reach=1, face=1, whisper=[0.0, 1.0], look=1, still=1, drop=1, lamp=0.9)),
        dict(scene="pew", text="Its hand is still on my shoulder.", cam=[1.9, 2.0, 0.76, 0.5], fx=["red"], sfx=["shoulder_sq"], p=dict(reach=1, sq=1, face=1, whisper=1, look=1, still=1, drop=1, lamp=0.9)),
        dict(scene="pew", text="Do I turn around... or keep singing?", cam=[1.3, 1.34, 0.5, 0.52], keep=PW_KEEP, fx=["red"], sfx=["shoulder_sq"], p=dict(reach=1, sq=1, face=1, whisper=1, still=1, drop=1, lamp=0.9), hold=0.4),
    ])

# 75 Grandma's Bells, Part 1 (2026-12-24 04:29 run, CHRISTMAS EVE night, for the Dec 24 20:31 UTC slot). Grandma's private ritual:
# every Christmas Eve she sneaks out back and shakes her sleigh bells at the back-door window (three shakes, her rhythm) so I run
# to "catch Santa". This year she's AWAY (snowed in two states from here) and her strap of bells is still hanging on the hook by the
# door, lit by the window candle (proof, in frame 1). Midnight: three shakes outside, her rhythm. A grey hand holds a strap of bells
# up to the glass... FLASH a face lowers into the TOP panes, far too tall, grinning. In her voice: "Come catch Santa, sweetheart."
# Vote OPEN IT / HIDE. Hook dont-away 85.6 (best-holding formula, run of 1; slot neighbours #64 dont-asleep-but, #74 dont-other).
# New scene `backdoor` (window candle = the one light), new sfx `bells3` (strap of bells on the GB_RING clock).
GB_KEEP = (280, 550, 900, 1210)    # the door window (hand + bells) and HER strap on the hook
GBELLS = dict(
    slug="75-grandmas-bells", part=1, style="noir", title="Grandma's Bells", series="GRANDMA'S BELLS, PART 1", amb="winterwin", amb_map=True, end=3.0,
    choice=(("OPEN IT", "open"), ("HIDE", "hide")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment open it, or hide. Follow for Part 2.",
    shots=[
        dict(scene="backdoor", hook="Don't open the door. Grandma's away, but someone's ringing her bells.", card="HER BELLS ARE HERE. WHO'S RINGING?",
             cam=[1.3, 1.34, 0.64, 0.39], keep=GB_KEEP, sfx=["bells3"], p=dict(ring=1, shake=1, hook=1)),
        dict(scene="backdoor", text="Every Christmas Eve, Grandma shakes her sleigh bells outside my door.", cam=[1.0, 1.08, 0.5, 0.45], sfx=["bells3"], p=dict(gma=1)),
        dict(scene="backdoor", text="She's snowed in this year.", cam=[1.35, 1.42, 0.43, 0.44], p=dict(gma=[1.0, 0.0], snow=2.0)),
        dict(scene="backdoor", text="Her bells are still right here.", cam=[1.8, 1.9, 0.84, 0.54], p=dict(hook=[0.0, 1.0])),
        dict(scene="backdoor", text="Midnight... three shakes. Then a face, way too high in the glass.", cam=[1.5, 1.75, 0.45, 0.42], flash=True, fx=["shake"], sfx=["bells3", "sting"],
             p=dict(ring=[0.3, 1.0], shake=1, fig=[0.0, 1.0], smile=[0.0, 1.0], lamp=0.9)),
        dict(scene="backdoor", say="Come catch Santa, sweetheart.", voice="grandma", cam=[1.9, 2.0, 0.45, 0.42], fx=["red"], p=dict(ring=1, fig=1, smile=1, breath=1, lamp=0.9)),
        dict(scene="backdoor", text="Do I open the door... or hide?", cam=[1.3, 1.34, 0.64, 0.39], keep=GB_KEEP, fx=["red"], sfx=["bells3"], p=dict(ring=1, shake=1, fig=1, smile=1, breath=1, hook=1, lamp=0.9), hold=0.4),
    ])

BN_KEEP = (130, 500, 760, 1230)    # the last stall (fingers on the door), Grandpa asleep and Bessie's bell
LASTSTALL = dict(
    slug="76-last-stall", part=1, style="noir", title="Last Stall", series="LAST STALL, PART 1", amb="barn", amb_map=True, end=3.0,
    choice=(("WAKE GRANDPA", "wake grandpa"), ("ANSWER IT", "answer it")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment wake grandpa, or answer it. Follow for Part 2.",
    shots=[
        dict(scene="barn", hook="Don't answer it. Grandpa's asleep, but the empty stall knows your name.", card="GRANDPA'S ASLEEP. WHO'S TALKING?",
             cam=[1.3, 1.34, 0.5, 0.43], keep=BN_KEEP, p=dict(hand=1, hook=1)),
        dict(scene="barn", text="Grandpa swears the animals talk at midnight on Christmas Eve.", cam=[1.0, 1.08, 0.5, 0.5], p=dict(gpa=1)),
        dict(scene="barn", text="So every year, he does Bessie's voice.", cam=[1.45, 1.55, 0.27, 0.68], p=dict(gpa=1)),
        dict(scene="barn", text="Tonight, he fell asleep first.", cam=[1.15, 1.22, 0.36, 0.64], p=dict(gpa=[1.0, 0.0])),
        dict(scene="barn", text="Bessie's right here. Her bell's still on.", cam=[1.6, 1.7, 0.72, 0.7], p=dict(hook=[0.0, 1.0])),
        dict(scene="barn", text="At midnight, something said my name... from the last stall.", cam=[1.6, 1.85, 0.5, 0.4], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(hand=1, fig=[0.0, 1.0], smile=[0.0, 1.0], chew=1, lamp=0.9)),
        dict(scene="barn", say="Merry Christmas, kiddo. Come closer.", voice="grandpa", cam=[1.9, 2.0, 0.5, 0.34], fx=["red"], p=dict(hand=1, fig=1, smile=1, chew=1, breath=1, lamp=0.9)),
        dict(scene="barn", text="Do I wake Grandpa... or answer it?", cam=[1.3, 1.34, 0.5, 0.43], keep=BN_KEEP, fx=["red"], p=dict(hand=1, fig=1, smile=1, chew=1, breath=1, hook=1, lamp=0.9), hold=0.4),
    ])

ST_KEEP = (178, 380, 848, 1330)    # the figure by the tree, my box with its tag, and my brother asleep on my shoulder
FIVEAM = dict(
    slug="77-five-oclock", part=1, style="noir", title="Five O'Clock", series="FIVE O'CLOCK, PART 1", amb="house", amb_map=True, end=3.0,
    choice=(("WAKE HIM", "wake him"), ("GO DOWN", "go down")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment wake him, or go down. Follow for Part 2.",
    shots=[
        dict(scene="stairtop", hook="Don't go down. Your brother's asleep, but someone's opening the presents.", card="HE'S ASLEEP. WHO'S UNWRAPPING?",
             cam=[1.3, 1.34, 0.5, 0.55], keep=ST_KEEP, sfx=["paper_rip"], p=dict(sit=1, rip=1, hook=1)),
        dict(scene="stairtop", text="Every Christmas at five, my brother whispers, Santa came.", cam=[1.0, 1.08, 0.4, 0.6], p=dict(kid=1)),
        dict(scene="stairtop", text="This year, he fell asleep on me.", cam=[1.25, 1.32, 0.3, 0.72], p=dict(kid=[1.0, 0.0])),
        dict(scene="stairtop", text="Downstairs, every box is ripped open... except mine.", cam=[1.6, 1.75, 0.55, 0.5], sfx=["paper_rip"], p=dict(sit=1, rip=1, tag=[0.0, 1.0])),
        dict(scene="stairtop", text="Then its head turned... slowly, all the way around.", cam=[1.6, 1.85, 0.56, 0.3], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(sit=1, turn=[0.0, 1.0], smile=[0.0, 1.0], lamp=0.9)),
        dict(scene="stairtop", say="Santa came. Come down.", voice="brother", cam=[2.4, 2.5, 0.56, 0.24], fx=["red"], p=dict(sit=1, turn=1, smile=1, lamp=0.9)),
        dict(scene="stairtop", text="Do I wake him... or go down?", cam=[1.3, 1.34, 0.5, 0.55], keep=ST_KEEP, fx=["red"], p=dict(sit=1, turn=1, smile=1, hook=1, lamp=0.9), hold=0.4),
    ])

# 64 Spider Fingers, Part 2 (2026-12-25 03:29 run, DUE PART 2: Part 1 = 308 IG views at ~10 h, 2.1x median 148, hold 46%).
# No vote visible yet (comment cache 20 h stale) -> PEEK (the option with a payoff). You peek: Grandma is AWAKE, mask up, staring at
# you, both hands still folded. The fingers tap your neck twice and walk back down, over the edge, under YOUR bed. Grandma shakes her
# head. FLASH: your quilt slides toward the gap (grey fingers on the edge, eyes in the dark). Grandma's voice, muffled, from under the
# bed: "Come see what Santa left you, sweetheart. Down here." Real Grandma mouths: "That's not me." Vote LOOK UNDER / CRAWL TO GRANDMA.
# Hook dont-other 85.6 (alts dont-other 85.8 "...but her voice isn't." = cryptic; 78.8 "...she's shaking her head").
# New airbed params: shake / mask / mouth (Grandma), gap (eyes under your bed), pull + grip (quilt dragged toward the gap).
SF2_KEEP = (100, 860, 560, 1320)   # Grandma's open eyes + folded hands, the gap under your bed (eyes + grey fingers on the edge)
SPIDER2 = dict(
    slug="64-spider-fingers", part=2, style="noir", title="Spider Fingers, Part 2", series="SPIDER FINGERS, PART 2", amb="bedroom", amb_map=True, end=3.0,
    choice=(("LOOK UNDER", "eye"), ("CRAWL TO GRANDMA", "run")), ask_foot="THE WINNER DECIDES PART 3",
    outro="Comment look under, or crawl to Grandma. Follow for Part 3.",
    shots=[
        dict(scene="airbed", hook="Don't look down. Grandma's awake, but her voice is under you.", card="SHE'S AWAKE. WHO'S UNDER YOU?",
             cam=[1.3, 1.36, 0.36, 0.72], keep=SF2_KEEP, sfx=["cloth"], p=dict(mask=1, shake=1, gap=1, grip=1, pull=[0.3, 0.45], still=1, lamp=0.9)),
        dict(scene="airbed", text="I played dead. But through my lashes... Grandma was staring at me.", cam=[2.1, 2.25, 0.26, 0.56], p=dict(walk=1.0, knuck=1.0, lift=1.0, mask=[0.0, 1.0], still=1, lamp=0.9)),
        dict(scene="airbed", text="The fingers tapped my neck twice... and crawled under my bed.", cam=[1.4, 1.55, 0.45, 0.82], sfx=["fingerwalk"],
             p=dict(walk=[1.0, 0.0], knuck=[1.0, 0.3], mask=1, still=1, lamp=0.9)),
        dict(scene="airbed", text="Grandma shook her head. Slowly.", cam=[2.2, 2.3, 0.26, 0.56], p=dict(mask=1, shake=[0.0, 1.0], still=1, lamp=0.9)),
        dict(scene="airbed", text="Then my quilt slid... toward the dark.", cam=[1.5, 1.7, 0.3, 0.84], flash=True, fx=["shake"], sfx=["sting", "cloth"],
             p=dict(mask=1, shake=1, gap=[0.2, 1.0], grip=[0.0, 1.0], pull=[0.0, 0.6], still=1, lamp=0.88)),
        dict(scene="airbed", say="Come see what Santa left you, sweetheart. Down here.", voice="grandma", muffle=True, cam=[1.25, 1.35, 0.3, 0.8], fx=["red"],
             p=dict(mask=1, gap=1, grip=1, pull=0.6, still=1, lamp=0.86)),
        dict(scene="airbed", text="And Grandma mouthed... that's not me.", cam=[2.2, 2.35, 0.26, 0.56], fx=["red"], p=dict(mask=1, mouth=1, gap=1, grip=1, pull=0.6, still=1, lamp=0.86)),
        dict(scene="airbed", text="Look under the bed... or crawl to Grandma?", cam=[1.3, 1.36, 0.36, 0.72], keep=SF2_KEEP, fx=["red"], sfx=["cloth"],
             p=dict(mask=1, shake=1, gap=1, grip=1, pull=[0.6, 0.7], still=1, lamp=0.86), hold=0.4),
    ])

# 72 Head Count, Part 2 (2026-12-25 05:29 run, DUE PART 2: Part 1 = 281 IG views at ~21 h = 2.0x the median of the last 10 (138),
# best young hold 59%). No vote visible (IG comment cache ~22 h stale) -> OPEN MY EYES (the option with a payoff). You open your
# eyes: the fifth bag hangs open, EMPTY. Grandpa's hands are still folded. Then cousin Emma rolls over, facing you. FLASH: her face
# is grey, eyes open. Grandpa, eyes shut: "Don't let it see you looking. It picked Emma." She smiles and mouths your name.
# Vote PULL HER OUT / PLAY DEAD. Hook dont-other 81.1 (dont-asleep-but 92.6 was a 3-in-a-row REPEAT). New cousinrow params
# eyes / empty / emma / esmile / mouth. Last shot = hook frame (loop).
CR2_KEEP = (60, 760, 700, 1450)    # Emma's grey face + the empty bag, and your open eyes
HEADCOUNT2 = dict(
    slug="72-head-count", part=2, style="noir", title="Head Count, Part 2", series="HEAD COUNT, PART 2", amb="house", amb_map=True, end=3.0,
    pron={"cousins": "kˈʌzᵊnz"},
    choice=(("PULL HER OUT", "pull"), ("PLAY DEAD", "dead")), ask_foot="THE WINNER DECIDES PART 3",
    outro="Comment pull her out, or play dead. Follow for Part 3.",
    shots=[
        dict(scene="cousinrow", hook="Don't look at Emma. The extra bag's empty, but her face is grey now.", card="THE BAG'S EMPTY. EMMA'S GREY.",
             cam=[1.36, 1.4, 0.42, 0.5], keep=CR2_KEEP, sfx=["cloth"], p=dict(eyes=1, empty=1, emma=1, esmile=0.6, still=1, drop=1, lamp=0.85)),
        dict(scene="cousinrow", text="So I opened my eyes.", cam=[1.7, 1.8, 0.28, 0.72], p=dict(eyes=[0.0, 1.0], still=1, drop=1, lamp=0.85)),
        dict(scene="cousinrow", text="The fifth bag was empty.", cam=[1.8, 1.95, 0.45, 0.62], sfx=["cloth"], p=dict(eyes=1, empty=[0.2, 1.0], still=1, drop=1, lamp=0.85)),
        dict(scene="cousinrow", text="Grandpa's hands were still folded.", cam=[2.0, 2.1, 0.22, 0.33], p=dict(eyes=1, empty=1, still=1, drop=1, lamp=0.85)),
        dict(scene="cousinrow", text="Then Emma rolled over... facing me.", cam=[1.9, 2.0, 0.47, 0.56], sfx=["cloth"], p=dict(eyes=1, empty=1, emma=[0.0, 0.25], still=1, drop=1, lamp=0.85)),
        dict(scene="cousinrow", text="Her face was grey. Her eyes were open.", cam=[2.1, 2.3, 0.47, 0.54], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(eyes=1, empty=1, emma=[0.25, 1.0], still=1, drop=1, lamp=0.8)),
        dict(scene="cousinrow", say="Don't let it see you looking. It picked Emma.", voice="grandpa", cam=[1.9, 2.0, 0.22, 0.42], fx=["red"],
             p=dict(eyes=1, empty=1, emma=1, whisper=[0.0, 1.0], still=1, drop=1, lamp=0.8)),
        dict(scene="cousinrow", text="Then she smiled... and mouthed my name.", cam=[2.2, 2.35, 0.47, 0.54], fx=["red"], p=dict(eyes=1, empty=1, emma=1, esmile=[0.0, 1.0], mouth=1, still=1, drop=1, lamp=0.8)),
        dict(scene="cousinrow", text="Do I pull her out... or play dead?", cam=[1.36, 1.4, 0.42, 0.5], keep=CR2_KEEP, fx=["red"], sfx=["cloth"],
             p=dict(eyes=1, empty=1, emma=1, esmile=1, still=1, drop=1, lamp=0.8), hold=0.4),
    ])

# 2026-12-25 11:29 run: Treehouse Bell, Part 2 (PREP, due by the 2x rule: P1 307 v vs bar 295; no votes, so the HIDE branch).
# You hid with Max under the sleeping bag, flashlight off. The rope goes slack, the bell goes quiet. Headlights: Mom's car is back
# (visible proof, car in the driveway). Two rings, the real cocoa basket comes up, Max laughs and crawls for it. FLASH ~55%: a long
# grey hand creeps in from behind YOU and closes on your sleeve, while Max is across the room with the flashlight. At your ear, in
# Mom's voice: "Shh. Don't ring back." Vote SCREAM FOR MOM / STAY HIDDEN. Last shot = hook frame (loop).
# NEW treehouse params car (Mom's car + headlights) and ghand (grey hand from behind you).
TH2_KEEP = (200, 820, 840, 1540)    # the grey hand on your sleeve + Max's flashlight
TREE2 = dict(
    slug="67-treehouse-bell", part=2, style="noir", title="Treehouse Bell, Part 2", series="TREEHOUSE BELL, PART 2", amb="treehouse", amb_map=True, end=3.0,
    choice=(("SCREAM FOR MOM", "scream"), ("STAY HIDDEN", "hide")), ask_foot="THE WINNER DECIDES PART 3",
    outro="Comment scream for Mom, or stay hidden. Follow for Part 3.",
    shots=[
        dict(scene="treehouse", hook="Don't move. Mom's home now, but something's holding your sleeve.", card="MAX IS OVER THERE. WHOSE HAND?",
             cam=[1.3, 1.36, 0.52, 0.66], keep=TH2_KEEP, p=dict(car=1, basket=1, ghand=1, aim=0.2, still=1, lamp=0.8)),
        dict(scene="treehouse", text="Two rings means Mom's cocoa. Last time, it wasn't her.", cam=[1.05, 1.12, 0.5, 0.55], sfx=["rope_bell2"], p=dict(taut=1, climb=1.0, ring=1, aim=0.6, lamp=0.9)),
        dict(scene="treehouse", text="We hid. The rope went slack...", cam=[1.6, 1.7, 0.5, 0.45], sfx=["creak"], p=dict(taut=[1.0, 0.0], aim=[0.6, 0.0], still=1, lamp=[0.9, 0.35])),
        dict(scene="treehouse", text="Then headlights. Mom's car.", cam=[1.8, 1.95, 0.4, 0.6], p=dict(car=[0.0, 1.0], still=1, lamp=0.4)),
        dict(scene="treehouse", text="Two rings. Real cocoa.", cam=[1.55, 1.65, 0.56, 0.5], sfx=["rope_bell2"], p=dict(car=1, ring=1, basket=[0.3, 1.0], aim=[0.0, 0.8], lamp=[0.4, 0.9])),
        dict(scene="treehouse", text="Max laughed... and crawled for it.", cam=[1.5, 1.6, 0.65, 0.6], p=dict(car=1, basket=1, aim=0.8, lamp=0.9)),
        dict(scene="treehouse", text="Then a cold hand... grabbed my sleeve.", cam=[1.5, 1.6, 0.36, 0.74], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(car=1, basket=1, ghand=[0.3, 1.0], aim=0.8, still=1, lamp=0.85)),
        dict(scene="treehouse", say="Hush. Don't ring back.", voice="mom", cam=[1.22, 1.28, 0.45, 0.62], fx=["red"], p=dict(car=1, basket=1, ghand=1, aim=0.8, still=1, lamp=0.8)),
        dict(scene="treehouse", text="Do I scream for Mom... or stay hidden?", cam=[1.3, 1.36, 0.52, 0.66], keep=TH2_KEEP, fx=["red"],
             p=dict(car=1, basket=1, ghand=1, aim=0.2, still=1, lamp=0.8), hold=0.4),
    ])

# 78 Whiteout, Part 1 (2026-12-25 16:29 run; Still On? spin-off due Dec 26 by the 2x rule). NEW location: an open blizzard field on
# the walk up from a drifted-shut road; NEW monster: a tall grey shape in the whiteout holding a second rope; NEW twist: Mom only
# brought one rope. Mom's ritual: every twenty steps, two tugs on the rope ("still there?"), I tug back. Tonight both her hands are
# full (lantern + baby brother) and two tugs come from BEHIND. Hook dont-other 88.0. New scene `whiteout`, sfx `rope_tug2`, amb `whiteout`.
# Rewatch detail: the second rope already lies slack in the snow behind me (rope2 0.6) in shots 2-4.
WO_KEEP = (230, 880, 720, 1300)    # me + both ropes + Mom's lantern arm
WHITEOUT = dict(
    slug="78-whiteout", part=1, style="noir", title="Whiteout", series="WHITEOUT, PART 1", amb="whiteout", amb_map=True, end=3.0,
    choice=(("UNTIE IT", "untie"), ("TUG BACK", "tug")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment untie it, or tug back. Follow for Part 2.",
    shots=[
        dict(scene="whiteout", hook="Don't tug back. Mom's hands are full, but your rope just tugged twice.", card="MOM'S HANDS ARE FULL. WHO TUGGED?", card_y=1500,
             cam=[1.32, 1.38, 0.36, 0.66], keep=WO_KEEP, sfx=["rope_tug2"], p=dict(walk=0.3, rope2=1, tautb=1, tugb=1, lamp=1.0)),
        dict(scene="whiteout", text="When snow buries the road, Mom ropes me to her belt.", cam=[1.02, 1.1, 0.5, 0.55], p=dict(walk=1, rope2=0.6)),
        dict(scene="whiteout", text="Every twenty steps, two tugs. Still there? I tug back.", cam=[1.7, 1.8, 0.5, 0.66], sfx=["rope_tug2"], p=dict(walk=1, tugf=1, mytug=1, rope2=0.6)),
        dict(scene="whiteout", text="Tonight she's carrying the lantern and my brother.", cam=[1.7, 1.8, 0.72, 0.6], p=dict(walk=1, rope2=0.6)),
        dict(scene="whiteout", text="Then two tugs... from behind me.", cam=[1.5, 1.6, 0.32, 0.68], flash=True, fx=["shake"], sfx=["rope_tug2", "sting"], p=dict(walk=[1, 0], rope2=1, tautb=[0.0, 1.0], tugb=1, shape=[0.0, 0.45])),
        dict(scene="whiteout", text="Something tall was holding the other end.", cam=[1.35, 1.45, 0.22, 0.62], fx=["shake"],
             p=dict(rope2=1, tautb=1, tugb=0.4, shape=[0.45, 1.0], lean=[0.0, 1.0], lamp=0.9)),
        dict(scene="whiteout", say="Don't tug back. I only brought one rope.", voice="mom", cam=[1.6, 1.7, 0.6, 0.55], fx=["red"],
             p=dict(rope2=1, tautb=1, shape=1, lean=1, whisper=[0.0, 1.0], lamp=0.9)),
        dict(scene="whiteout", text="Do I untie it... or tug back?", cam=[1.32, 1.38, 0.36, 0.66], keep=WO_KEEP, fx=["red"], sfx=["rope_tug2"],
             p=dict(walk=0.3, rope2=1, tautb=1, tugb=1, shape=1, lean=1, lamp=0.9), hold=0.4),
    ])

FF_KEEP = (330, 560, 885, 1560)    # the glass with Dad + the cellar door + its gap
FIRSTFOOT = dict(
    slug="79-first-foot", part=1, style="noir", title="First Foot", series="FIRST FOOT, PART 1", amb="nyehall", amb_map=True, end=3.0,
    choice=(("LET IT IN", "letin"), ("KEEP IT SHUT", "shut")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment let it in, or keep it shut. Follow for Part 2.",
    shots=[
        dict(scene="firstfoot", hook="Don't open your cellar. Dad's outside, but it knocks like him.", card="DAD'S OUT FRONT. WHO'S KNOCKING?", card_y=1150,
             cam=[1.32, 1.38, 0.62, 0.62], keep=FF_KEEP, sfx=["slowknock3"], p=dict(dad=1, knock=1, fingers=0.55, fw=1.0)),
        dict(scene="firstfoot", text="Dad stepped outside with coal.", cam=[1.02, 1.1, 0.5, 0.5], p=dict(dad=[0.0, 1.0], fw=0.6)),
        dict(scene="firstfoot", text="At midnight he knocks three times, for luck.", cam=[1.22, 1.3, 0.5, 0.56], p=dict(dad=1, fw=1.0)),
        dict(scene="firstfoot", text="Fireworks. Dad checked his watch.", cam=[1.9, 2.0, 0.5, 0.42], p=dict(dad=1, watch=[0.0, 1.0], fw=1.2)),
        dict(scene="firstfoot", text="Three slow knocks... from the cellar.", cam=[1.45, 1.55, 0.78, 0.6], flash=True, fx=["shake"], sfx=["slowknock3", "sting"], p=dict(dad=1, watch=1, knock=1, fw=1.0)),
        dict(scene="firstfoot", text="Grey fingers slid coal under it.", cam=[1.6, 1.75, 0.72, 0.86], p=dict(dad=1, fingers=[0.0, 1.0], coal=[0.0, 1.0], fw=0.9)),
        dict(scene="firstfoot", say="Don't. Whoever's first in... stays all year.", voice="dad", cam=[1.8, 1.9, 0.5, 0.42], fx=["red"],
             p=dict(dad=1, watch=0, fingers=1, coal=1, fw=0.8)),
        dict(scene="firstfoot", text="Do I let it in... or keep it shut?", cam=[1.32, 1.38, 0.62, 0.62], keep=FF_KEEP, fx=["red"], sfx=["slowknock3"],
             p=dict(dad=1, knock=1, fingers=0.55, coal=1, fw=1.0), hold=0.4),
    ])

# 80 Car Wash, Part 1 (2026-12-25 23:29 run). Fresh Part 1 in the winning shape (trusted parent's private ritual + the parent VISIBLE
# elsewhere in frame 1 + the ritual touch arrives anyway). NEW location: inside the car in a tunnel car wash at night; NEW monster: a
# long grey hand + forearm pressed flat on the outside of my window through the foam; NEW twist: Dad, watching from the lobby, drops his
# coffee and mouths "don't". Dad's ritual: when the blue brush comes, he presses his palm to the lobby glass and I match it on my window.
# Hook dont-away 85.6 (alts 85.6 / 73.6). New scene `carwash`, sfx `glasspress`, amb `carwash`.
CW_KEEP = (150, 340, 790, 940)     # Dad in the lobby window + the grey hand on my glass
CARWASH = dict(
    slug="80-car-wash", part=1, style="noir", title="Car Wash", series="CAR WASH, PART 1", amb="carwash", amb_map=True, end=3.0,
    choice=(("PRESS BACK", "press"), ("DUCK DOWN", "duck")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment press back, or duck down. Follow for Part 2.",
    shots=[
        dict(scene="carwash", hook="Don't press back. Dad's outside, but a hand is on your window.", card="DAD'S OUTSIDE. WHOSE HAND?", card_y=1200,
             cam=[1.32, 1.38, 0.5, 0.42], keep=CW_KEEP, sfx=["glasspress"], p=dict(hand=1, press=1, spread=0.4, brush=-0.4)),
        dict(scene="carwash", text="Every car wash, Dad waits in the lobby.", cam=[1.02, 1.1, 0.5, 0.45], p=dict(brush=[1.1, 0.75])),
        dict(scene="carwash", text="When the brush comes, we both press the glass.", cam=[1.25, 1.35, 0.42, 0.52],
             p=dict(dadpalm=1, myhand=[0.0, 1.0], brush=[0.1, 0.35])),
        dict(scene="carwash", text="Tonight he had coffee in one hand, phone in the other.", cam=[1.9, 2.0, 0.34, 0.37], p=dict(brush=[0.0, 0.15])),
        dict(scene="carwash", text="Then a hand pressed my window... from outside.", cam=[1.5, 1.6, 0.62, 0.42], flash=True, fx=["shake"],
             sfx=["glasspress", "sting"], p=dict(hand=1, press=1, spread=0.0, brush=-0.4)),
        dict(scene="carwash", text="Grey fingers spread out, waiting for mine.", cam=[1.6, 1.75, 0.66, 0.36], p=dict(hand=1, spread=[0.0, 1.0], press=0.4, brush=-0.4)),
        dict(scene="carwash", text="Dad dropped his coffee. He mouthed: don't.", cam=[1.9, 2.0, 0.34, 0.37], fx=["red"],
             p=dict(hand=1, spread=1, drop=[0.0, 1.0], mouth=[0.0, 1.0], brush=-0.4)),
        dict(scene="carwash", text="Do I press back... or duck down?", cam=[1.32, 1.38, 0.5, 0.42], keep=CW_KEEP, fx=["red"], sfx=["glasspress"],
             p=dict(hand=1, press=1, spread=0.4, drop=1, brush=-0.4), hold=0.4),
    ])

# 81 Thirteen, Part 1 (2026-12-26 06:29 run). Fresh Part 1 in the winning shape (trusted parent's private ritual + the parent VISIBLE in
# frame with BOTH hands busy + the ritual touch arrives anyway). NEW location: an apartment elevator at night (new scene `elevator`);
# NEW monster: a long grey hand from the empty side of the car; NEW twist: the elevator stops at the floor the building doesn't have.
# Dad's ritual: he holds my hand every ride up until the floor light skips from 12 to 14. Hook "other" 83.0 (alts dont-other 85.6 /
# 84.4, only-knows 81.4): breaks the 9-in-10 dont-other run (dont-other = our weakest hold, 28.6 %).
EL_KEEP = (300, 250, 600, 700)     # the floor indicator + the top of the doors
THIRTEEN = dict(
    slug="81-thirteen", part=1, style="noir", title="Thirteen", series="THIRTEEN, PART 1", amb="elevator", amb_map=True, end=3.0,
    choice=(("LET GO", "letgo"), ("HOLD ON", "hold")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment let go, or hold on. Follow for Part 2.",
    shots=[
        dict(scene="elevator", hook="Our building has no 13th floor. Your elevator just stopped there.", card="THERE IS NO 13TH FLOOR", card_y=1150,
             cam=[1.45, 1.55, 0.5, 0.3], keep=EL_KEEP, sfx=["ding"], p=dict(floor="13", flick=0.7, doors=0.0)),
        dict(scene="elevator", text="The buttons go twelve, fourteen. Dad says we still pass it.", cam=[1.0, 1.1, 0.5, 0.5], p=dict(floor="12", flick=0.2)),
        dict(scene="elevator", text="So he holds my hand until the light skips.", cam=[1.3, 1.4, 0.42, 0.66], p=dict(floor="12", myhand=1, bags=0, flick=0.2)),
        dict(scene="elevator", text="Tonight he had a grocery bag in each hand.", cam=[1.25, 1.35, 0.3, 0.68], p=dict(floor="12", myhand=1, flick=0.2)),
        dict(scene="elevator", text="Twelve... skipped... and a cold hand closed around mine.", cam=[1.5, 1.65, 0.6, 0.74], flash=True, fx=["shake"],
             sfx=["squeeze2", "sting"], p=dict(floor="12", skip=1, myhand=1, grey=[0.2, 1.0], squeeze=1, flick=0.5)),
        dict(scene="elevator", text="Then we stopped. The light said thirteen.", cam=[1.5, 1.6, 0.5, 0.25], sfx=["ding"], p=dict(floor="13", grey=1, myhand=1, flick=0.9)),
        dict(scene="elevator", say="Don't let go first. It hates that.", voice="dad", cam=[1.3, 1.4, 0.45, 0.68], fx=["red"],
             p=dict(floor="13", grey=1, myhand=1, squeeze=1, flick=0.6)),
        dict(scene="elevator", text="The doors opened. Do I let go... or hold on?", cam=[1.45, 1.55, 0.5, 0.3], keep=EL_KEEP, fx=["red"], sfx=["door_open"],
             p=dict(floor="13", doors=[0.0, 0.45], fig=1, grey=1, myhand=1, flick=0.7), hold=0.4),
    ])

# 82 Push Off, Part 1 (2026-12-26 12:29 run): Dad skates backwards pulling me by both mittens; when I wobble he lets go with one hand
# and steadies my back. Tonight both his hands stay on mine, and a hand pushes my back anyway. NEW location (town pond rink at night,
# scene `rink`), NEW monster (a too-tall thing skating behind me, seen as a second shadow + grey fingers over my shoulder).
RK_KEEP = (40, 1180, 640, 1600)    # Dad's gloves on my mittens + the grey hand on my shoulder
RINK = dict(
    slug="82-push-off", part=1, style="noir", title="Push Off", series="PUSH OFF, PART 1", amb="rink", amb_map=True, end=3.0,
    choice=(("FALL DOWN", "fall"), ("KEEP SKATING", "skate")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment fall down, or keep skating. Follow for Part 2.",
    shots=[
        dict(scene="rink", hook="Only Dad steadies your back. He has both your hands, so who's pushing?", card="DAD HAS BOTH YOUR HANDS", card_y=600,
             cam=[1.3, 1.38, 0.5, 0.8], keep=RK_KEEP, sfx=["shoulder_sq"], p=dict(grey=1, shadow2=1)),
        dict(scene="rink", text="Dad skates backwards, pulling me by both mittens.", cam=[1.0, 1.08, 0.5, 0.5], p=dict(spd=1.0)),
        dict(scene="rink", text="If I wobble, one hand steadies my back.", cam=[1.15, 1.25, 0.6, 0.7], p=dict(onehand=[0.0, 1.0])),
        dict(scene="rink", text="Tonight I wobbled... and both his hands stayed on mine.", cam=[1.45, 1.55, 0.5, 0.8], p=dict(onehand=0)),
        dict(scene="rink", text="Then something pressed between my shoulders... and pushed.", cam=[1.35, 1.5, 0.32, 0.82], flash=True, fx=["shake"],
             sfx=["shoulder_sq", "sting"], p=dict(grey=[0.2, 1.0], push=[0.0, 1.0], spd=1.8)),
        dict(scene="rink", text="Two shadows on the ice. Mine... and a tall one.", cam=[1.35, 1.45, 0.78, 0.6], p=dict(shadow2=[0.3, 1.0], grey=1, spd=1.4)),
        dict(scene="rink", say="Keep your feet moving. Don't look back.", voice="dad", cam=[1.5, 1.6, 0.5, 0.47], fx=["red"], p=dict(look=1, grey=1, shadow2=1, spd=1.4)),
        dict(scene="rink", text="Do I fall down... or keep skating?", cam=[1.3, 1.38, 0.5, 0.8], keep=RK_KEEP, fx=["red"],
             sfx=["shoulder_sq"], p=dict(grey=1, shadow2=1, spd=1.4), hold=0.4),
    ])

# 73 Still On?, Part 8 (2026-12-26 15:29 run, RUN TO HER branch; P7 vote not visible yet in the 15 h IG comment cache, the audience
# picks the bold-but-safe option, and RUN TO HER is the only option that gets me off the sled). I run to Grandma; she opens her door
# ... for IT (the rider on my sled wears my face, new rmimic); Dad carries it inside, door shuts, lights out; then two taps on my boot
# (the Part 1 ritual) from behind. Hook only-knows 93.8. Vote KNOCK / TURN AROUND. New sledpath params: off view + porch, door,
# plight, nodad, rmimic.
SL8_KEEP = (300, 560, 700, 1330)    # the rider with your face on the sled + Grandma's open door + your boots in the snow
_S8 = dict(seyes=1, smile=1, off=1, far=0.45, porch=1, gma=1, gwave=1, still=1, lamp=0.9)
SLED8 = dict(
    slug="73-still-on", part=8, style="noir", title="Still On?, Part 8", series="STILL ON?, PART 8", amb="snowpath", amb_map=True, end=3.0,
    choice=(("KNOCK", "knock"), ("TURN AROUND", "turn")), ask_foot="THE WINNER DECIDES PART 9",
    outro="Comment knock, or turn around. Follow for Part 9.",
    shots=[
        dict(scene="sledpath", hook="Only Grandma knows your face. Tonight she let the wrong one in.", card="SHE LET THE WRONG ONE IN.", card_y=1480,
             cam=[1.3, 1.34, 0.5, 0.5], keep=SL8_KEEP, p=dict(_S8, door=1, rider=1, rturn=1, rmimic=1)),
        dict(scene="sledpath", text="So I jumped off and ran to her.", cam=[1.02, 1.1, 0.5, 0.55], p=dict(_S8, far=[0.3, 0.45], still=0, rider=1)),
        dict(scene="sledpath", text="Grandma saw me... and opened her door.", cam=[1.7, 1.8, 0.56, 0.36], p=dict(_S8, rider=1, door=[0.0, 1.0])),
        dict(scene="sledpath", text="The thing on my sled turned around... with my face.", cam=[1.8, 1.9, 0.5, 0.5], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(_S8, door=1, rider=1, rturn=[0.4, 1.0], rmimic=[0.0, 1.0])),
        dict(scene="sledpath", say="Come inside, sweetheart. You're freezing.", voice="grandma", cam=[1.7, 1.8, 0.56, 0.36],
             p=dict(_S8, door=1, rider=1, rturn=1, rmimic=1)),
        dict(scene="sledpath", text="Dad carried it in. The door shut.", cam=[1.3, 1.4, 0.5, 0.45],
             p=dict(_S8, nodad=1, rider=0, door=[1.0, 0.0], plight=[1.0, 0.0], lamp=0.4)),
        dict(scene="sledpath", text="Then behind me... two taps on my boot.", cam=[1.6, 1.7, 0.52, 0.7], fx=["red"], sfx=["boot_tapt"],
             p=dict(_S8, nodad=1, rider=0, plight=0, reach=1, tap=1, lamp=0.4)),
        dict(scene="sledpath", text="Do I knock on her door... or turn around?", cam=[1.3, 1.34, 0.5, 0.5], keep=SL8_KEEP, fx=["red"], sfx=["boot_tapt"],
             p=dict(_S8, nodad=1, rider=0, plight=0, reach=1, tap=1, lamp=0.4), hold=0.4),
    ])

# 83 Guess Who, Part 1 (prepped 2026-12-26 16:29 run; scene `wheel` + `wheel` bed built and rendered 17:29 run). Mom's ritual at the winter fair: at the top of the Ferris wheel she covers my eyes and whispers "guess who".
# Tonight we stop at the top, Mom points at the fireworks with BOTH hands... and cold hands cover my eyes from behind, where our
# open seat has nothing but the drop. NEW location (Ferris wheel gondola at a winter fair), NEW monster (long grey hands from
# below the seat back, a voice that copies Mom's whisper), parent VISIBLE and in motion (top-3 shape). Vote SAY MOM / PULL THEM OFF.
WH_KEEP = (330, 660, 770, 1120)    # Mom pointing with both hands + the grey hands over my eyes
WHEEL = dict(
    slug="83-guess-who", part=1, style="noir", title="Guess Who", series="GUESS WHO, PART 1", amb="wheel", amb_map=True, end=3.0,
    choice=(("SAY MOM", "mom"), ("PULL THEM OFF", "pull")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment say mom, or pull them off. Follow for Part 2.",
    shots=[
        dict(scene="wheel", hook="Don't guess. Mom's pointing at the fireworks, but someone's covering your eyes.", card="MOM'S POINTING. WHOSE HANDS?",
             card_y=1480, cam=[1.3, 1.38, 0.5, 0.45], keep=WH_KEEP, p=dict(top=1, point=1, grey=1, fw=1)),
        dict(scene="wheel", text="Mom and I always ride the Ferris wheel.", cam=[1.0, 1.08, 0.5, 0.5], p=dict(rise=[0.0, 0.6], fw=0.4)),
        dict(scene="wheel", text="At the top, she covers my eyes... guess who.", cam=[1.5, 1.6, 0.42, 0.42], p=dict(top=1, mhands=1)),
        dict(scene="wheel", text="Tonight we stopped at the top... and Mom pointed at the fireworks.", cam=[1.05, 1.12, 0.45, 0.4], p=dict(top=1, point=[0.0, 1.0], fw=1)),
        dict(scene="wheel", text="Then... cold hands closed over my eyes.", cam=[1.3, 1.42, 0.55, 0.42], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(top=1, point=1, fw=1, grey=[0.0, 1.0])),
        dict(scene="wheel", say="Guess who.", voice="mom", cam=[1.6, 1.7, 0.6, 0.4], fx=["red"], p=dict(top=1, point=1, fw=1, grey=1)),
        dict(scene="wheel", text="Mom's still pointing. And behind our seat... there's only the drop.", cam=[1.0, 1.06, 0.5, 0.5],
             p=dict(top=1, point=1, fw=1, grey=1, drop=[0.0, 1.0])),
        dict(scene="wheel", text="Do I say Mom... or pull them off?", cam=[1.3, 1.38, 0.5, 0.45], keep=WH_KEEP, fx=["red"],
             p=dict(top=1, point=1, grey=1, fw=1), hold=0.4),
    ])

# 84 Blast Off, Part 1 (prepped 2026-12-26 21:29 run; new scene `cartlot`). Mom's ritual: after shopping she races our cart across
# the snowy lot and yells "blast off" at the last lamp. Tonight, before she can, something under the cart says it in her voice,
# then a grey hand comes up through the bottom rack round my ankle while Mom keeps running. NEW location (supermarket parking lot
# from the cart's kid seat), NEW monster (the thing riding the bottom rack), parent VISIBLE and in motion (top-3 shape).
# Hook only-knows 84.2 (dont-other would be the 3rd in a row after Guess Who + Treehouse Bell P2). Vote KICK / TELL MOM.
CT_KEEP = (230, 480, 680, 1560)    # Mom's face + both gloves on the handle + the grey hand on my boot
CARTLOT = dict(
    slug="84-blast-off", part=1, style="noir", title="Blast Off", series="BLAST OFF, PART 1", amb="cartlot", amb_map=True, end=3.0,
    choice=(("KICK", "kick"), ("TELL MOM", "tell")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment kick, or tell Mom. Follow for Part 2.",
    shots=[
        dict(scene="cartlot", hook="Only your mom says blast off. Something under your cart said it first.", card="MOM DIDN'T SAY IT.",
             card_y=620, cam=[1.3, 1.36, 0.5, 0.62], keep=CT_KEEP, p=dict(spd=1.0, grey=1, glint=1)),
        dict(scene="cartlot", text="After shopping, Mom races our cart to the car.", cam=[1.0, 1.08, 0.5, 0.5], p=dict(spd=1.0)),
        dict(scene="cartlot", text="At the last lamp, she yells... blast off.", cam=[1.45, 1.55, 0.5, 0.36], p=dict(spd=1.0, yell=[0.0, 1.0], look=1)),
        dict(scene="cartlot", text="Tonight she took a breath... and something under me said it first.", cam=[1.15, 1.25, 0.5, 0.55],
             p=dict(spd=1.0, glint=[0.0, 1.0])),
        dict(scene="cartlot", say="Blast off.", voice="mom", cam=[1.7, 1.8, 0.45, 0.9], fx=["red"], p=dict(spd=1.0, glint=1)),
        dict(scene="cartlot", text="Then... a cold hand closed around my ankle.", cam=[1.45, 1.6, 0.4, 0.85], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(spd=1.0, glint=1, grey=[0.0, 1.0])),
        dict(scene="cartlot", text="Mom's still running. She thinks I'm laughing.", cam=[1.08, 1.16, 0.5, 0.58], p=dict(spd=1.0, grey=1, look=1)),
        dict(scene="cartlot", text="Do I kick it off... or tell Mom?", cam=[1.3, 1.36, 0.5, 0.62], keep=CT_KEEP, fx=["red"],
             p=dict(spd=1.0, grey=1, glint=1), hold=0.4),
    ])

# 85 Whistle Back, Part 1 (prepped 2026-12-27 00:29 run; NEW scene `haywagon` still to build). Grandpa's ritual: every Sunday
# night he drives us home across the snowy field on the tractor, me in the hay wagon behind, and he whistles the whole way so I
# know he's there. Tonight he pulls his scarf over his mouth against the cold... and the whistling doesn't stop: it comes from the
# hay behind me. Then the hay leans on my back. NEW location (hay wagon behind a tractor, field at night), NEW monster (the thing
# in the hay), parent VISIBLE and in motion (top-3 shape). Hook only-knows 80.0 (run of 2 after Blast Off: soft cap). Vote
# JUMP OFF / WHISTLE BACK.
HW_KEEP = (230, 560, 760, 1420)    # Grandpa's scarfed face on the tractor seat + my shoulder + the grey hand in the hay
HAYWAGON = dict(
    slug="85-whistle-back", part=1, style="noir", title="Whistle Back", series="WHISTLE BACK, PART 1", amb="haywagon", amb_map=True, end=3.0,
    choice=(("JUMP OFF", "jump"), ("WHISTLE BACK", "whistle")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment jump off, or whistle back. Follow for Part 2.",
    shots=[
        dict(scene="haywagon", hook="Only your grandpa whistles that song. Something behind you just did.", card="HIS MOUTH IS COVERED.",
             card_y=365, cam=[1.3, 1.36, 0.5, 0.55], keep=HW_KEEP, p=dict(spd=1.0, scarf=1, grey=1, look=1)),
        dict(scene="haywagon", text="Every Sunday, Grandpa drives us home.", cam=[1.0, 1.08, 0.5, 0.5], p=dict(spd=1.0)),
        dict(scene="haywagon", text="He whistles the whole way... so I know he's there.", cam=[1.5, 1.6, 0.47, 0.43], p=dict(spd=1.0, whistle=1, look=1), sfx=["grandpa_tune"]),
        dict(scene="haywagon", text="Tonight it got cold. He pulled his scarf over his mouth.", cam=[1.8, 1.9, 0.47, 0.4], p=dict(spd=1.0, look=1, scarf=[0.0, 1.0])),
        dict(scene="haywagon", text="The whistling... didn't stop.", cam=[1.15, 1.25, 0.5, 0.6], p=dict(spd=1.0, scarf=1, hay=[0.0, 1.0]), sfx=["grandpa_tune_back"]),
        dict(scene="haywagon", text="Then... the hay behind me leaned on my back.", cam=[1.45, 1.6, 0.5, 0.8], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(spd=1.0, scarf=1, hay=1, grey=[0.0, 1.0])),
        dict(scene="haywagon", text="Grandpa waved. He thinks it was me.", cam=[1.08, 1.16, 0.5, 0.5], p=dict(spd=1.0, scarf=1, grey=1, wave=1, look=1)),
        dict(scene="haywagon", text="Do I jump off... or whistle back?", cam=[1.3, 1.36, 0.5, 0.55], keep=HW_KEEP, fx=["red"],
             p=dict(spd=1.0, scarf=1, grey=1, look=1), hold=0.4),
    ])

# 86 Hold Your Breath, Part 1 (prepped 2026-12-27 03:29 run; NEW scene `nightbus`). Mom's ritual: on the last bus home we both hold
# our breath through the tunnel till the orange lights end. Tonight the bus is empty behind us, we're both holding... and something
# behind my head is breathing: the window by my ear fogs up, then grey fingers curl over our seat back. Mom opens her eyes and stares
# at the window, not at me. NEW location (night bus in a tunnel, looking back at our row), NEW monster (the breather in the empty
# seat behind), NEW proof (puffed cheeks = visible breath-holding while the window fogs). Parent VISIBLE, in motion, both of us
# still. Hook dont-other 87.0 (run of 1; breaks the only-knows run of 2). Vote BREATHE / KEEP HOLDING.
NB_KEEP = (120, 470, 780, 1010)    # both faces (puffed cheeks) + the fingers on the seat top + the fogged window by my head
NIGHTBUS = dict(
    slug="86-hold-your-breath", part=1, style="noir", title="Hold Your Breath", series="HOLD YOUR BREATH, PART 1", amb="nightbus", amb_map=True, end=3.0,
    choice=(("BREATHE", "breathe"), ("KEEP HOLDING", "hold")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment breathe, or keep holding. Follow for Part 2.",
    shots=[
        dict(scene="nightbus", hook="Don't breathe in the tunnel. Something behind you still is.", card="MOM IS HOLDING HER BREATH.",
             card_y=300, cam=[1.3, 1.36, 0.47, 0.5], keep=NB_KEEP, p=dict(tun=1, puff=1, mepuff=1, fog=1, grey=1, eyes=1)),
        dict(scene="nightbus", text="Mom and I take the last bus home.", cam=[1.0, 1.08, 0.5, 0.5], p=dict(tun=0, puff=0, mepuff=0, meyes=1)),
        dict(scene="nightbus", text="In tunnels, we hold our breath... till the lights end.", cam=[1.3, 1.4, 0.5, 0.42],
             p=dict(tun=1, puff=[0.0, 1.0], mepuff=[0.0, 1.0])),
        dict(scene="nightbus", text="Tonight, nobody else got on.", cam=[1.2, 1.3, 0.6, 0.42], p=dict(tun=1, puff=1, mepuff=1, empty=1)),
        dict(scene="nightbus", text="Halfway through... I heard breathing. Slow. Right behind my head.", cam=[1.6, 1.75, 0.22, 0.46],
             p=dict(tun=1, puff=1, mepuff=1, fog=[0.0, 1.0]), sfx=["breath_back"]),
        dict(scene="nightbus", text="Then... cold fingers curled over my seat.", cam=[1.5, 1.65, 0.42, 0.55], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(tun=1, puff=1, mepuff=1, fog=1, grey=[0.0, 1.0])),
        dict(scene="nightbus", text="Mom opened her eyes. She's staring at the window... not at me.", cam=[1.6, 1.7, 0.66, 0.4],
             p=dict(tun=1, puff=1, mepuff=1, fog=1, grey=1, eyes=1)),
        dict(scene="nightbus", text="Do I breathe... or keep holding?", cam=[1.3, 1.36, 0.47, 0.5], keep=NB_KEEP, fx=["red"],
             p=dict(tun=1, puff=1, mepuff=1, fog=1, grey=1, eyes=1), hold=0.4),
    ])

# 2026-12-27 06:29 run: Reel 87 "Twenty Strokes" (fresh Part 1, top-3 shape: parent VISIBLE, in motion, touch from behind). Dad rows us
# home across the lake from Grandma's; a rower faces backwards, so he faces ME and sees what's behind me. Our ritual: he counts every
# stroke out loud, twenty to our dock. Tonight at nineteen he stops counting and lifts the oars out of the water... but the boat keeps
# moving, faster. Something wet touches the back of my neck; Dad stares over my shoulder and won't say what he sees.
# NEW location (rowboat on a night lake, new scene `rowboat`), NEW monster (the thing in the water pushing the boat), NEW proof (oars up
# and dripping while foam slides past the hull). Hook "other" 77.8 (run of 1, breaks dont-other/only-knows; other holds 33.6% vs
# dont-other 28.6%). Vote TURN AROUND / GRAB THE OARS.
RB_KEEP = (150, 380, 750, 1500)    # Dad's staring face + the lifted dripping blades + the wet hand at my shoulder
ROWBOAT = dict(
    slug="87-twenty-strokes", part=1, style="noir", title="Twenty Strokes", series="TWENTY STROKES, PART 1", amb="lake", amb_map=True, end=3.0,
    choice=(("TURN AROUND", "turn"), ("GRAB THE OARS", "oars")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment turn around, or grab the oars. Follow for Part 2.",
    shots=[
        dict(scene="rowboat", hook="Dad stopped rowing. Your boat didn't.", card="DAD'S OARS ARE UP.",
             card_y=250, cam=[1.3, 1.36, 0.5, 0.56], keep=RB_KEEP, p=dict(row=0, up=1, spd=1, stare=1, wet=1)),
        dict(scene="rowboat", text="Dad rows us home across the lake.", cam=[1.0, 1.08, 0.5, 0.5], sfx=["oar_stroke"], p=dict(row=1, spd=0.6, count=0)),
        dict(scene="rowboat", text="He counts every stroke out loud... Twenty to our dock.", cam=[1.35, 1.45, 0.5, 0.45], sfx=["oar_stroke"],
             p=dict(row=1, spd=0.6, count=1)),
        dict(scene="rowboat", text="Tonight, at nineteen... he stopped counting.", cam=[1.6, 1.75, 0.5, 0.42], p=dict(row=[1.0, 0.0], spd=0.6, count=0, stare=[0.0, 0.6])),
        dict(scene="rowboat", text="He lifted the oars out of the water.", cam=[1.15, 1.25, 0.5, 0.48], sfx=["oar_drips"], p=dict(row=0, up=[0.0, 1.0], spd=0.6, stare=0.6)),
        dict(scene="rowboat", text="But we kept moving. Faster.", cam=[1.25, 1.4, 0.5, 0.62], sfx=["oar_drips"], p=dict(row=0, up=1, spd=[0.6, 1.4], stare=0.8)),
        dict(scene="rowboat", text="Then... something wet touched the back of my neck.", cam=[1.35, 1.5, 0.38, 0.68], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(row=0, up=1, spd=1.4, stare=1, wet=[0.0, 1.0])),
        dict(scene="rowboat", text="Dad's staring past my shoulder... and won't say what he sees.", cam=[1.7, 1.8, 0.5, 0.42],
             p=dict(row=0, up=1, spd=1.4, stare=1, wet=1)),
        dict(scene="rowboat", text="Do I turn around... or grab the oars?", cam=[1.3, 1.36, 0.5, 0.56], keep=RB_KEEP, fx=["red"],
             p=dict(row=0, up=1, spd=1, stare=1, wet=1), hold=0.4),
    ])

# 73 Still On?, Part 9 PREP (2026-12-27 07:29 run, TURN AROUND branch; P8 = x1.57 FAST HOLDS, hold 58% at 11 h, best young Reel, but its
# KNOCK / TURN AROUND vote isn't visible yet: Windsor's IG comment cache is 21 h old). I turn around from Grandma's dark door: REAL Dad
# is standing on the path with my sleeping sister, both mittens under her knees (so who did "Dad" carry in?). "Get on. That house
# hasn't been Grandma's for years." I sit; he taps my boot twice, the real ritual. FLASH ~55%: two more taps from behind, and the
# face rising beside me is mine (mimic). It whispers "Still on?" in my voice. Vote ANSWER IT / KICK IT. Hook dont-other 85.8 (alts
# 81.4 / 76.6 / 52.2). porch=0: we face away from the cabin now. Not in STORIES until it's due (render ONLY=73-still-on PART=9 after
# swapping it in for nothing: add SLED9 to STORIES). KNOCK branch = SLED9_KNOCK (below, prepped 09:29 run).
SL9_KEEP = (90, 300, 760, 1350)    # Dad's turned face + sister + the mimic face rising at left + your boots
_S9 = dict(stop=1, still=1, lamp=0.9)
SLED9 = dict(
    slug="73-still-on", part=9, style="noir", title="Still On?, Part 9", series="STILL ON?, PART 9", amb="snowpath", amb_map=True, end=3.0,
    choice=(("ANSWER IT", "answer"), ("KICK IT", "kick")), ask_foot="THE WINNER DECIDES THE ENDING",
    outro="Comment answer it, or kick it. Follow for the ending.",
    shots=[
        dict(scene="sledpath", hook="Don't knock. Dad never went inside, so who did he carry in?", card="DAD NEVER WENT INSIDE.", card_y=1480,
             cam=[1.3, 1.34, 0.45, 0.45], keep=SL9_KEEP, p=dict(_S9, dturn=1, face=1, rise=1, mimic=1, grip=1)),
        dict(scene="sledpath", text="Two taps on my boot... so I turned around.", cam=[1.02, 1.12, 0.5, 0.55], sfx=["boot_tapt"], p=dict(_S9, reach=1, tap=1)),
        dict(scene="sledpath", text="Dad was right there. My sister asleep on his back.", cam=[2.0, 2.1, 0.5, 0.3], p=dict(_S9)),
        dict(scene="sledpath", say="Get on. That isn't Grandma's house anymore.", voice="dad", cam=[1.9, 2.0, 0.5, 0.3],
             p=dict(_S9, dturn=[0.0, 1.0], whisper=1)),
        dict(scene="sledpath", text="I sat down. He tapped my boot twice... Still on?", cam=[1.45, 1.55, 0.55, 0.68], sfx=["boot_tapt"],
             p=dict(_S9, mtap=[0.0, 1.0])),
        dict(scene="sledpath", text="Then two more taps... from behind me.", cam=[1.45, 1.55, 0.3, 0.45], flash=True, fx=["shake"], sfx=["boot_tapt", "sting"],
             p=dict(_S9, reach=1, tap=1, grab=1, face=[0.0, 1.0], rise=[0.3, 1.0], mimic=1)),
        dict(scene="sledpath", say="Still on?", voice="mimic", cam=[1.7, 1.8, 0.25, 0.4], fx=["red"],
             p=dict(_S9, grab=1, face=1, rise=1, mimic=1)),
        dict(scene="sledpath", text="Dad stared right over my head.", cam=[1.55, 1.65, 0.36, 0.34],
             p=dict(_S9, dturn=[0.2, 1.0], face=1, rise=1, mimic=1, grip=1)),
        dict(scene="sledpath", text="Do I answer it... or kick it off?", cam=[1.3, 1.34, 0.45, 0.45], keep=SL9_KEEP, fx=["red"], sfx=["boot_tapt"],
             p=dict(_S9, dturn=1, face=1, rise=1, mimic=1, grip=1), hold=0.4),
    ])

# 73 Still On?, Part 9 KNOCK branch PREP (2026-12-27 09:29 run; render with ALT=SLED9_KNOCK only if the P8 vote comes in KNOCK).
# P8 ended at Grandma's dark door after Dad carried the thing with my face inside. I knock two, then two (Grandma's knock); the porch
# light comes back on, small footsteps, the door opens... and the one answering is ME: my blue hat, my face, my smile (dfig, new).
# It says "Who's there?" in my voice; Grandma calls from inside "Sweetheart? Who's at the door?"; it holds the door open for me.
# Vote SHOUT / GO INSIDE (finale). Last shot = hook framing (loop). New: noir dfig/dsmile/dknock + sound door_knock22.
SL9K_KEEP = (440, 500, 640, 760)    # the open door + the thing with my face in it
_S9K = dict(seyes=1, smile=1, off=1, far=0.45, porch=1, nodad=1, rider=0, still=1, lamp=0.4)
SLED9_KNOCK = dict(
    slug="73-still-on", part=9, style="noir", title="Still On?, Part 9", series="STILL ON?, PART 9", amb="snowpath", amb_map=True, end=3.0,
    choice=(("SHOUT", "shout"), ("GO INSIDE", "inside")), ask_foot="THE WINNER DECIDES THE ENDING",
    outro="Comment shout, or go inside. Follow for the ending.",
    shots=[
        dict(scene="sledpath", hook="Don't knock. You're outside, but you just opened her door.", card="YOU JUST OPENED HER DOOR.", card_y=1480,
             cam=[2.6, 2.7, 0.585, 0.40], keep=SL9K_KEEP, p=dict(_S9K, door=1, plight=1, dfig=1, dsmile=0.6)),
        dict(scene="sledpath", text="So I knocked. Two, then two... like Grandma taught me.", cam=[1.9, 2.0, 0.585, 0.42], sfx=["door_knock22"],
             p=dict(_S9K, door=0, plight=0, dknock=1)),
        dict(scene="sledpath", text="The porch light came back on.", cam=[1.5, 1.6, 0.56, 0.40], p=dict(_S9K, door=0, plight=[0.0, 1.0])),
        dict(scene="sledpath", text="Small footsteps... then the door opened.", cam=[2.1, 2.3, 0.585, 0.41], p=dict(_S9K, plight=1, door=[0.0, 1.0], dfig=1)),
        dict(scene="sledpath", text="It had my hat... my face... my smile.", cam=[3.0, 3.2, 0.585, 0.38], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(_S9K, plight=1, door=1, dfig=1, dsmile=[0.0, 1.0])),
        dict(scene="sledpath", say="Who's there?", voice="mimic", cam=[2.8, 2.9, 0.585, 0.38], fx=["red"], p=dict(_S9K, plight=1, door=1, dfig=1, dsmile=1)),
        dict(scene="sledpath", say="Sweetheart? Who's at the door?", voice="grandma", cam=[1.8, 1.9, 0.56, 0.40], p=dict(_S9K, plight=1, door=1, dfig=1, dsmile=1)),
        dict(scene="sledpath", text="It smiled wider... and held the door open for me.", cam=[2.3, 2.4, 0.585, 0.40], p=dict(_S9K, plight=1, door=1, dfig=1, dsmile=1)),
        dict(scene="sledpath", text="Do I shout for Grandma... or go inside?", cam=[2.6, 2.7, 0.585, 0.40], keep=SL9K_KEEP, fx=["red"],
             p=dict(_S9K, door=1, plight=1, dfig=1, dsmile=0.6), hold=0.4),
    ])

# 88 Dryer Six, Part 1 (2026-12-27 12:29 run; fresh Part 1 for the 20:29 slot). Mom's private ritual: every Sunday night at the
# 24-hour laundromat we knock twice on our dryer's glass, for luck. Tonight dryer six knocks back, twice, from inside; Mom keeps
# folding, eyes down. The drum stops... and a grey hand presses flat on the glass, wearing MY striped pajamas from our load.
# NEW location (laundromat, new scene `laundromat`), NEW monster (the thing in the dryer wearing my clothes), NEW proof (a palm
# pressed on the round window of a stopped drum). Parent visible + in motion (folding). Hook dont-other 94.8 (alts 84.4 dont-other,
# 62.6 only-knows, 50.6 other). Vote KNOCK BACK / GRAB MOM.
LD_KEEP = (300, 520, 880, 1000)    # Mom folding + dryer six with the hand on its glass
_LD = dict(fold=1, spin=1)
LAUNDRO = dict(
    slug="88-dryer-six", part=1, style="noir", title="Dryer Six", series="DRYER SIX, PART 1", amb="laundromat", amb_map=True, end=3.0,
    choice=(("KNOCK BACK", "knock"), ("GRAB MOM", "mom")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment knock back, or grab Mom. Follow for Part 2.",
    shots=[
        dict(scene="laundromat", hook="Don't knock back. Mom's folding, but dryer six is knocking.", card="DRYER SIX IS KNOCKING.",
             card_y=1300, cam=[1.3, 1.36, 0.62, 0.5], keep=LD_KEEP, sfx=["dryer_knock2"], p=dict(_LD, knock=1, hand=1, stop=1)),
        dict(scene="laundromat", text="Every Sunday, Mom and I do laundry.", cam=[1.0, 1.08, 0.5, 0.5], p=dict(_LD)),
        dict(scene="laundromat", text="We knock twice on our dryer... for luck.", cam=[1.7, 1.8, 0.74, 0.5], sfx=["dryer_knock2"],
             p=dict(_LD, fold=0, mknock=1)),
        dict(scene="laundromat", text="Then two knocks came back... from inside.", cam=[2.0, 2.15, 0.83, 0.49], sfx=["dryer_knock2"],
             p=dict(_LD, knock=1)),
        dict(scene="laundromat", text="Then the drum stopped...", cam=[1.9, 2.0, 0.83, 0.49], p=dict(_LD, stop=[0.0, 1.0])),
        dict(scene="laundromat", text="and a hand pressed flat against the glass.", cam=[2.2, 2.4, 0.83, 0.5], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(_LD, stop=1, hand=[0.0, 1.0], flick=1)),
        dict(scene="laundromat", text="It was wearing my pajamas.", cam=[2.6, 2.75, 0.83, 0.52], p=dict(_LD, stop=1, hand=1, flick=0.4)),
        dict(scene="laundromat", text="Mom kept folding... She never looked up.", cam=[1.8, 1.9, 0.45, 0.42], p=dict(_LD, stop=1, hand=1, flick=0.3)),
        dict(scene="laundromat", text="Do I knock back... or grab Mom?", cam=[1.3, 1.36, 0.62, 0.5], keep=LD_KEEP, fx=["red"], sfx=["dryer_knock2"],
             p=dict(_LD, knock=1, hand=1, stop=1), hold=0.4),
    ])

STORIES = [KITCHEN, SLEEPOVER, KNOCK, GIFT, PRINTS, ALERT, KNOCK2, TAP, CODE, PAGE13, MIRROR, HONKS, CAROL, PORCH, HONKS2, WHISTLE, COLD, SLEEP2, HOT, WALKIE, SKY, LULLABY, GAMES, BELL, CANDLE, ICE, LULL2, PHOTO, BELL2, PICKLE, RINGS, LULL3, PHOTO2, ODK1, ODK1P2, PICKLE2, ODK1P3, ODK2, ODK3, RINGS2, PICKLE3, HEART, STAIRS, ADVENT, DRIVE, MUSICBOX, TOOTH, BUNK, DOORGAP, SOLSTICE, ODK4, PLOW, SANTA, FLAG, LOCKUP, AIDS, ODK4P2, ANGELS, SQUEEZE, ZIPS, LOG, SQUEEZE2, FORT, ZIPS2, TRAIN, ZIPS3, ZIPS4, HAIR, RAD, ROCK, POCKET, HAIR2, PALM, PALM2, LASTLINE, SPIDER, SNUG, HULL, TREE, SKY, LIFT, SCOOT, XMASEVE, HEADCOUNT, SLED, BACKROW, GBELLS, LASTSTALL, FIVEAM, SLED2, SPIDER2, HEADCOUNT2, SLED3, TREE2, SLED4, WHITEOUT, SLED5, FIRSTFOOT, CARWASH, SLED6, THIRTEEN, SLED7, RINK, SLED8, WHEEL, CARTLOT, HAYWAGON, NIGHTBUS, ROWBOAT, LAUNDRO]

# 89 Hold Tight, Part 1 (2026-12-27 13:29 run; PREPPED, scene `snowmobile` TODO). Spin-off of Still On? (P8 crossed the 2x line at
# 469 v): same shape (a trusted grown-up's back to me, me riding behind at night in snow, something extra riding with us) but a NEW
# location (Grandpa's snowmobile across the frozen lake), NEW monster (a thing that rides behind me and does Grandpa's voice), NEW twist
# (the voice I trust comes from BEHIND me, so the man I'm holding isn't Grandpa). Ritual: at every pressure crack Grandpa yells "hold
# tight" and I squeeze twice. Hook dont-other 85.6 (alts 85.6 / 79.4 only-knows / 37.8). Vote LET GO / HOLD TIGHT.
# In STORIES since the 16:29 run (appended right after this dict).
SM_KEEP = (110, 420, 770, 1300)    # (660 wide so the 1.36 hook zoom fits) Grandpa's face + me over his shoulder + the grey arm over mine
SNOWMO = dict(
    slug="89-hold-tight", part=1, style="noir", title="Hold Tight", series="HOLD TIGHT, PART 1", amb="snowmobile", amb_map=True, end=3.0,
    choice=(("LET GO", "go"), ("HOLD TIGHT", "hold")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment let go, or hold tight. Follow for Part 2.",
    shots=[
        dict(scene="snowmobile", hook="Don't let go. Grandpa's driving, but his voice is behind you.", card="HIS VOICE IS BEHIND ME.",
             card_y=1300, cam=[1.3, 1.36, 0.44, 0.42], keep=SM_KEEP, sfx=["squeeze2"], p=dict(grey=1, peek=1, sq=1, speed=1)),
        dict(scene="snowmobile", text="Grandpa drives us home over the ice.", cam=[1.0, 1.08, 0.5, 0.45], p=dict(speed=1)),
        dict(scene="snowmobile", text="At every crack he yells hold tight... and I squeeze twice.", cam=[1.6, 1.7, 0.4, 0.42], sfx=["squeeze2"],
             p=dict(speed=1, shout=[0.0, 1.0], sq=1)),
        dict(scene="snowmobile", text="Tonight, I squeezed...", cam=[2.0, 2.1, 0.36, 0.6], sfx=["squeeze2"], p=dict(speed=1, sq=1)),
        dict(scene="snowmobile", text="and two arms squeezed me back. From behind.", cam=[1.8, 1.95, 0.32, 0.45], sfx=["shoulder_sq"],
             p=dict(speed=1, sq=1, grey=[0.0, 1.0])),
        dict(scene="snowmobile", text="Then, right in my ear... hold tight.", cam=[2.3, 2.5, 0.3, 0.4], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(speed=1, grey=1, peek=[0.0, 1.0])),
        dict(scene="snowmobile", text="It was Grandpa's voice.", cam=[2.7, 2.8, 0.28, 0.36], p=dict(speed=1, grey=1, peek=1)),
        dict(scene="snowmobile", text="So who am I holding?", cam=[2.2, 2.35, 0.52, 0.38], p=dict(speed=1, grey=1, peek=1, fake=[0.0, 1.0])),
        dict(scene="snowmobile", text="Do I let go... or hold tight?", cam=[1.3, 1.36, 0.44, 0.42], keep=SM_KEEP, fx=["red"], sfx=["squeeze2"],
             p=dict(speed=1, grey=1, peek=1, sq=1, fake=1), hold=0.4),
    ])
STORIES.append(SNOWMO)   # moved into STORIES 2026-12-27 16:29 (scene + bed built 15:29); render Dec 28

# 90 Thirteen Lamps, Part 1 (2026-12-27 19:29 run). Fresh Part 1, MISSING TIME premise (trends.md 2026-12-27 14:40, first seen on a
# viral corn-maze story; moved to winter + a family ritual). Ritual: walking home from sledding over the footbridge, Dad counts the
# lamps out loud: twelve, then home. Tonight Dad's away; I count alone and Dad's voice right behind me says "thirteen" (a second,
# taller shadow beside mine), my watch jumps 9:40 PM -> 3:12 AM, and the lamps never end. NEW location + scene `footbridge`, NEW
# monster (a thing behind you that counts in Dad's voice), NEW twist (missing time / the bridge doesn't end). Not a text twist.
# Hook formula dont-away (best hold 38.2%; breaks the 2x dont-other streak): hookscore 92.6 STRONG (alts 85.6 / 84.4 / 61.2 / 50.6).
# Vote KEEP COUNTING / TURN AROUND.
_FB = dict(walk=1.0, home=0.0, plates=1.0)
FB_KEEP = (520, 560, 900, 1500)    # the nearest number plate + the two shadows
LAMPS = dict(
    slug="90-thirteen-lamps", part=1, style="noir", title="Thirteen Lamps", series="THIRTEEN LAMPS, PART 1", amb="snowpath", amb_map=True, end=3.0,
    choice=(("KEEP COUNTING", "count"), ("TURN AROUND", "turn")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment keep counting, or turn around. Follow for Part 2.",
    shots=[
        dict(scene="footbridge", hook="Don't count past twelve. Dad's away, but his voice said thirteen.", card="THE BRIDGE HAS TWELVE LAMPS.",
             card_y=1300, cam=[1.3, 1.36, 0.68, 0.41], keep=FB_KEEP, p=dict(_FB, near=13, z1=4.6, walk=0.35, shadow2=1)),
        dict(scene="footbridge", text="Every night, Dad walks me home over the footbridge.", cam=[1.0, 1.08, 0.5, 0.5],
             sfx=["steps_snow"], p=dict(_FB, near=8, z1=5.0, dad=1, home=1)),
        dict(scene="footbridge", text="He counts the lamps. Twelve... then home.", cam=[1.5, 1.62, 0.72, 0.44],
             p=dict(_FB, near=12, z1=6.5, dad=1, home=1)),
        dict(scene="footbridge", text="Tonight he's away. I count alone.", cam=[1.1, 1.18, 0.5, 0.52], sfx=["steps_snow"], p=dict(_FB, near=9, z1=5.0)),
        dict(scene="footbridge", text="Ten. Eleven. Twelve...", cam=[1.6, 1.7, 0.74, 0.45], p=dict(_FB, near=11, z1=6.5, walk=1.6)),
        dict(scene="footbridge", text="and Dad's voice behind me said... thirteen.", cam=[1.25, 1.35, 0.6, 0.6], flash=True, fx=["shake"],
             sfx=["sting"], p=dict(_FB, near=13, z1=5.0, walk=0.3, shadow2=[0.0, 1.0])),
        dict(scene="footbridge", text="My watch jumped. 9:40... 3:12.", cam=[1.15, 1.22, 0.52, 0.55], keep=(240, 700, 690, 1120), p=dict(_FB, view="watch", near=13, z1=5.0, walk=0.2, jump=[0.0, 1.0], clock="9:40", clock2="3:12", shadow2=1)),
        dict(scene="footbridge", text="And the lamps... never stopped.", cam=[1.0, 1.1, 0.5, 0.45], p=dict(_FB, near=21, z1=5.0, walk=1.2, shadow2=1, flick=0.5)),
        dict(scene="footbridge", text="Do I keep counting... or turn around?", cam=[1.3, 1.36, 0.68, 0.41], keep=FB_KEEP, fx=["red"],
             p=dict(_FB, near=13, z1=4.6, walk=0.35, shadow2=1), hold=0.4),
    ])
STORIES.append(LAMPS)   # moved into STORIES 2026-12-27 20:29 (Dryer Six posted, backlog 1); shadows r3 darker

# ------------------------------------------------------------------ Reel 91 Marco (2026-12-28 00:29 run): fresh Part 1, new location
# (a hotel's indoor pool after dark on a winter trip), new monster (something in the deep end that answers Polo in my voice, then
# lies on the bottom looking up), parent visible + in motion (Dad, eyes shut, swims toward it). Scene `hotelpool` + bed `pool`.
_HP = dict(dz=0.3, dx=450, lights=0)
HP_KEEP = (280, 690, 620, 1000)    # the head between DEEP and 9 FT + Dad swimming toward it (r2: Dad at dz 0.62, above the card)
MARCO = dict(
    slug="91-marco", part=1, style="noir", title="Marco", series="MARCO, PART 1", amb="pool", amb_map=True, end=3.0,
    choice=(("YELL STOP", "stop"), ("SAY POLO", "polo")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment yell stop, or say Polo. Follow for Part 2.",
    shots=[
        dict(scene="hotelpool", hook="Don't say Polo. The deep end already did, in your voice.", card="THE DEEP END SAID POLO.",
             card_y=1300, cam=[1.3, 1.36, 0.47, 0.53], keep=HP_KEEP, p=dict(_HP, dz=0.62, dx=410, it=1, away=1, swim=0.6)),
        dict(scene="hotelpool", text="At hotels, Dad and I play Marco Polo.", cam=[1.0, 1.08, 0.5, 0.55], sfx=["swim"],
             p=dict(_HP, lights=1)),
        dict(scene="hotelpool", text="Eyes shut, he calls Marco. I say Polo.", cam=[1.6, 1.7, 0.5, 0.72], p=dict(_HP, lights=1, call=1)),
        dict(scene="hotelpool", text="Tonight he called Marco...", cam=[1.1, 1.25, 0.5, 0.62], p=dict(_HP, call=1, flick=0.3)),
        dict(scene="hotelpool", text="And the deep end answered, in my voice... Polo.", cam=[1.5, 1.65, 0.48, 0.5], flash=True, fx=["shake"],
             sfx=["sting"], p=dict(_HP, it=[0.0, 1.0])),
        dict(scene="hotelpool", text="Dad turned... and swam toward it.", cam=[1.15, 1.25, 0.47, 0.56], sfx=["swim"],
             p=dict(_HP, it=1, away=1, swim=1, dz=[0.3, 0.5], dx=[450, 420])),
        dict(scene="hotelpool", text="Something lay on the bottom, looking up.", cam=[1.0, 1.1, 0.5, 0.45],
             p=dict(_HP, view="deep", bottom=1, look=[0.0, 1.0], dadlegs=1, flick=0.3)),
        dict(scene="hotelpool", text="Do I yell stop... or say Polo?", cam=[1.3, 1.36, 0.47, 0.53], keep=HP_KEEP, fx=["red"],
             p=dict(_HP, dz=0.62, dx=410, it=1, away=1, swim=0.6), hold=0.4),
    ])
STORIES.append(MARCO)   # added 2026-12-28 00:29 (backlog 1 after Hold Tight posted); render for the 05:29 slot

# ------------------------------------------------------------------ Reel 92 Blink Back (2026-12-28 03:29 run): fresh Part 1, new location
# (a dome tent in our own snowy backyard), family ritual (at bedtime Mom blinks the kitchen light twice, I blink my flashlight back),
# tonight Mom camps out with us and is asleep beside me when the kitchen light blinks twice, a too-tall shape in the window waves,
# the back door opens. Parent visible in every frame (asleep = the proof). Scene `yardtent` + bed `yardtent`.
# Hook formula dont-asleep-but (36.4% hold, n=14): hookscore 85.6 STRONG (alts 84.2 / 81.4 / 81.4 / 37.8). Vote BLINK BACK / WAKE MOM.
_YT = dict(kitchen=1.0, mom=1.0, snore=0.6)
YT_KEEP = (200, 540, 700, 1190)    # the kitchen window (light + silhouette) + Mom's sleeping face
BLINK = dict(
    slug="92-blink-back", part=1, style="noir", title="Blink Back", series="BLINK BACK, PART 1", amb="yardtent", amb_map=True, end=3.0,
    choice=(("BLINK BACK", "blink"), ("WAKE MOM", "wake")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment blink back, or wake Mom. Follow for Part 2.",
    shots=[
        dict(scene="yardtent", hook="Don't blink back. Mom's asleep beside you, but her light just blinked.", card="MOM'S ASLEEP. HER LIGHT BLINKED.",
             card_y=1300, cam=[1.3, 1.36, 0.5, 0.63], keep=YT_KEEP, p=dict(_YT, who=1, wave=1)),
        dict(scene="yardtent", text="At bedtime, Mom blinks the kitchen light. I blink back.", cam=[1.0, 1.1, 0.5, 0.5],
             sfx=["click"], p=dict(_YT, mom=0, blinks=2, torch=[0.3, 1.0], beam=1, myblinks=2)),
        dict(scene="yardtent", text="Tonight, she camped out with us.", cam=[1.5, 1.62, 0.3, 0.68], sfx=["snore"], p=dict(_YT, kitchen=0.0)),
        dict(scene="yardtent", text="And the kitchen light... blinked twice.", cam=[1.35, 1.48, 0.38, 0.42], flash=True, fx=["shake"],
             sfx=["sting"], p=dict(_YT, blinks=2, bt=1.3)),
        dict(scene="yardtent", text="Something in the window waved.", cam=[1.6, 1.72, 0.37, 0.4], p=dict(_YT, who=[0.0, 1.0], wave=1)),
        dict(scene="yardtent", text="The back door is opening.", cam=[1.4, 1.5, 0.62, 0.45], p=dict(_YT, who=1, door=[0.0, 0.8], prints=[0.0, 0.5])),
        dict(scene="yardtent", text="Do I blink back... or wake Mom?", cam=[1.3, 1.36, 0.5, 0.63], keep=YT_KEEP, fx=["red"],
             p=dict(_YT, who=1, wave=1, door=0.8, prints=0.5, torch=1, beam=0), hold=0.4),
    ])
STORIES.append(BLINK)   # added 2026-12-28 03:29 (backlog 1 after Thirteen Lamps posted); render for the 08:31 slot

# ------------------------------------------------------------------ Reel 93 Wave Back (2026-12-28 04:29 run): fresh Part 1, new location
# (the back seat of our car at a highway toll booth on a snowy night), family ritual (every road trip Dad pays the toll for the car
# behind us), tonight Dad falls asleep before the toll and the toll lady says the car behind already paid for ours; in the rear-view
# mirror: OUR car, our red sled on the roof, Dad (same beanie, same red pompom) driving it, eyes open, waving. Parent visible in every
# frame (asleep = the proof). Scene `tollbooth` + bed `tollidle`. Hook formula dont-asleep-but (35.4 % hold, n=15): hookscore 85.6
# STRONG (alts 80.2 / 79.3 / 73.6). Vote WAVE BACK / WAKE DAD.
_TB = dict(snore=0.7)
TB_KEEP = (240, 270, 720, 800)     # the mirror (twin) + Dad asleep
WAVEBACK = dict(
    slug="93-wave-back", part=1, style="noir", title="Wave Back", series="WAVE BACK, PART 1", amb="tollbooth", amb_map=True, end=3.0,
    choice=(("WAVE BACK", "wave"), ("WAKE DAD", "wake")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment wave back, or wake Dad. Follow for Part 2.",
    shots=[
        dict(scene="tollbooth", hook="Don't wave back. Dad's asleep, but he's driving the car behind you.", card="DAD'S ASLEEP. HE'S BEHIND US.",
             card_y=1560, cam=[1.6, 1.66, 0.5, 0.33], keep=TB_KEEP, p=dict(_TB, twin=1, wave=1)),
        dict(scene="tollbooth", text="Every trip, Dad pays the toll for the car behind us.", cam=[1.0, 1.1, 0.4, 0.36],
             p=dict(_TB, arm=[0.0, 1.0])),
        dict(scene="tollbooth", text="Tonight, he fell asleep before the toll.", cam=[1.6, 1.72, 0.7, 0.44], sfx=["snore"], p=dict(_TB)),
        dict(scene="tollbooth", text="The toll lady said... the car behind already paid.", cam=[1.5, 1.6, 0.2, 0.34], p=dict(_TB, arm=1, reach=[0.0, 0.7])),
        dict(scene="tollbooth", text="In the mirror... our car. Dad's driving it.", cam=[1.7, 1.85, 0.5, 0.22], flash=True, fx=["shake"],
             sfx=["sting"], p=dict(_TB, twin=1, look=1)),
        dict(scene="tollbooth", text="And he's waving at me.", cam=[1.9, 2.0, 0.55, 0.21], p=dict(_TB, twin=1, wave=[0.0, 1.0], hi=1)),
        dict(scene="tollbooth", text="Do I wave back... or wake Dad?", cam=[1.6, 1.66, 0.5, 0.33], keep=TB_KEEP, fx=["red"],
             p=dict(_TB, twin=1, wave=1, gate=0.6), hold=0.4),
    ])
STORIES.append(WAVEBACK)   # added 2026-12-28 04:29 (backlog 2: prepped only); render after Marco posts (05:29+) for the 11:31 slot

# ------------------------------------------------------------------ Reel 91 Marco, Part 2 (2026-12-28 08:29 run): follows SAY POLO
# (P1 at 280 v / 10.2 s at 3 h = x1.79 FAST; pace.py projects ~477 v at 24 h vs the 437 2x line = MAYBE; built so the 14:29 slot has it
# if the 12 h read confirms). Same hotel pool, new look: Dad turns back, a second Dad rises beside him, both eyes shut, both call Marco;
# the tell is that only one of them makes ripples (scene param `twin`, no wake). Hook dont-other 94.8 STRONG. Vote LEFT / RIGHT.
_HP2 = dict(dz=0.36, dx=330, lights=0, away=0, call=0, twin=1, tx=570, tz=0.38, ripa=0.85)
HP2_KEEP = (180, 640, 720, 980)
MARCO2 = dict(
    slug="91-marco", part=2, style="noir", title="Marco, Part 2", series="MARCO, PART 2", amb="pool", amb_map=True, end=3.0,
    choice=(("LEFT", "left"), ("RIGHT", "right")), ask_foot="THE WINNER DECIDES PART 3",
    outro="Comment left, or right. Follow for Part 3.",
    shots=[
        dict(scene="hotelpool", hook="Don't pick a Dad. Only one of them makes ripples.", card="TWO DADS. ONE MAKES RIPPLES.",
             card_y=1600, cam=[1.3, 1.38, 0.5, 0.6], keep=HP2_KEEP, p=dict(_HP2, call=1, tcall=1)),
        dict(scene="hotelpool", text="You voted Polo, so I said it.", cam=[1.0, 1.08, 0.5, 0.55], sfx=["swim"],
             p=dict(_HP2, twin=0, dz=0.5, dx=420, away=1, swim=1, it=1)),
        dict(scene="hotelpool", text="Dad stopped swimming... and turned back to me.", cam=[1.25, 1.35, 0.47, 0.55],
             p=dict(_HP2, twin=0, dz=0.45, dx=400, away=[1.0, 0.0], it=[1.0, 0.0], flick=0.3)),
        dict(scene="hotelpool", text="Then, right beside him... another Dad came up.", cam=[1.35, 1.45, 0.5, 0.6], keep=HP2_KEEP, flash=True, fx=["shake"],
             sfx=["sting"], p=dict(_HP2, twin=[0.0, 1.0])),
        dict(scene="hotelpool", text="Same face. Eyes shut. Both calling Marco.", cam=[1.5, 1.6, 0.5, 0.6], keep=HP2_KEEP, p=dict(_HP2, call=1, tcall=1)),
        dict(scene="hotelpool", text="But only one of them makes ripples.", cam=[1.45, 1.55, 0.5, 0.6], keep=HP2_KEEP, p=dict(_HP2, flick=0.3)),
        dict(scene="hotelpool", text="And the thing on the bottom was gone.", cam=[1.0, 1.1, 0.5, 0.45],
             p=dict(_HP2, view="deep", bottom=0, dadlegs=1, flick=0.3)),
        dict(scene="hotelpool", text="Which Dad do I swim to... left, or right?", cam=[1.3, 1.38, 0.5, 0.6], keep=HP2_KEEP, fx=["red"],
             p=dict(_HP2, call=1, tcall=1), hold=0.4),
    ])
STORIES.append(MARCO2)   # added 2026-12-28 08:29 (backlog 1 after Blink Back posted); candidate for the 14:29 slot if Marco P1 confirms 2x

# ------------------------------------------------------------------ Reel 91 Marco, Part 3 (2026-12-29 01:29 run): follows LEFT (2-0 at 5 h)
# New place in the lodge (serial rule): the hot tub room (scene `hottub`). I pulled the ripple-making Dad out; his hand is ice cold and,
# on the tiles, only MY footprints are wet; then in the hot tub a wet head with the red goggle mark comes up. Vote LET GO / KEEP HOLDING.
# Hook dont-other 85.6 STRONG ("Don't let go. Dad's holding your hand, but his footprints are dry."; alts 88.0 too long, 83.0, 38.4).
_HTF = dict(view="floor", trail=1, drip=1, frost=0.35)
HTF_KEEP = (130, 820, 800, 1490)   # my wet trail + feet and Dad's dry feet
MARCO3 = dict(
    slug="91-marco", part=3, style="noir", title="Marco, Part 3", series="MARCO, PART 3", amb="pool", amb_map=True, end=3.0,
    choice=(("LET GO", "letgo"), ("KEEP HOLDING", "hold")), ask_foot="THE WINNER DECIDES PART 4",
    outro="Comment let go, or keep holding. Follow for Part 4.",
    shots=[
        dict(scene="hottub", hook="Don't let go. Dad's holding your hand, but his footprints are dry.", card="DRIPPING WET. DRY FOOTPRINTS.",
             card_y=420, cam=[1.3, 1.36, 0.5, 0.7], keep=HTF_KEEP, p=dict(_HTF)),
        dict(scene="hotelpool", text="Left won, so I grabbed the Dad with ripples.", cam=[1.25, 1.35, 0.42, 0.6], sfx=["swim"],
             p=dict(_HP2, call=1, tcall=1)),
        dict(scene="hottub", text="We ran for the hot tub room.", cam=[1.0, 1.1, 0.5, 0.55], sfx=["door_open"],
             p=dict(hand=1, door=[0.0, 0.8], myprints=[0.0, 1.0])),
        dict(scene="hottub", text="His hand was ice cold.", cam=[1.6, 1.72, 0.3, 0.85], p=dict(hand=1, door=0.8, myprints=1)),
        dict(scene="hottub", text="On the tiles... only my footprints were wet.", cam=[1.0, 1.3, 0.5, 0.6], flash=True, fx=["shake"],
             sfx=["sting"], p=dict(_HTF, frost=[0.0, 1.0])),
        dict(scene="hottub", text="Then, in the hot tub... Dad came up.", cam=[1.3, 1.45, 0.5, 0.6],
             p=dict(head=[0.0, 1.0], hand=1, door=0.8, myprints=1)),
        dict(scene="hottub", text="So whose hand am I holding?", cam=[2.0, 2.1, 0.5, 0.57], p=dict(head=1, eyes=1, hand=1, door=0.8, myprints=1)),
        dict(scene="hottub", text="Do I let go... or keep holding?", cam=[1.3, 1.36, 0.5, 0.7], keep=HTF_KEEP, fx=["red"],
             p=dict(_HTF, frost=1.0), hold=0.4),
    ])
STORIES.append(MARCO3)   # added 2026-12-29 01:29 (prepped only, backlog 2); render after Shadow Dog posts (02:29+) for the 08:29 slot

# ------------------------------------------------------------------ Reel 94 Drive-Thru (2026-12-28 10:29 run): fresh Part 1, new location
# (the back seat of our car at a burger drive-thru speaker on a snowy night), family ritual (every Friday Mom orders, then whispers our
# secret extra: one moon cookie), tonight her throat is too sore to talk, she points, and the speaker says the secret order in her voice
# while her lips stay shut; then "Make it two. One for the one under your seat." Parent visible in frame 1 (her shut mouth = the proof).
# Scene `drivethru` + bed `drivethru` + sfx `speaker`. Hook formula only-knows (Secret Knock shape): hookscore 85.6. Vote LOOK DOWN / DRIVE AWAY.
_DT = dict(board=1.0)
DT_KEEP = (120, 560, 700, 860)     # the speaker (LED + rings) + Mom's shut mouth
DRIVETHRU = dict(
    slug="94-drive-thru", part=1, style="noir", title="Drive-Thru", series="DRIVE-THRU, PART 1", amb="drivethru", amb_map=True, end=3.0,
    choice=(("LOOK DOWN", "look"), ("DRIVE AWAY", "drive")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment look down, or drive away. Follow for Part 2.",
    shots=[
        dict(scene="drivethru", hook="Only Mom knows our secret order. The speaker just said it.", card="ONLY MOM KNOWS OUR ORDER",
             card_y=1300, cam=[1.35, 1.42, 0.42, 0.45], keep=DT_KEEP, sfx=["speaker"], p=dict(_DT, speak=1, throat=1, wide=0.6)),
        dict(scene="drivethru", text="Every Friday, Mom orders, then whispers our secret... one moon cookie.", cam=[1.3, 1.42, 0.35, 0.42],
             p=dict(_DT, warm=1, lean=[0.0, 1.0], mouth=1, moon=[0.0, 1.0])),
        dict(scene="drivethru", text="Tonight she lost her voice. She just points.", cam=[1.2, 1.3, 0.5, 0.45],
             p=dict(_DT, scarf=0.6, point=[0.0, 1.0])),
        dict(scene="drivethru", text="The speaker crackled... and one moon cookie. In her voice.", cam=[1.7, 1.85, 0.24, 0.46], flash=True,
             sfx=["sting", "speaker"], p=dict(_DT, scarf=0.6, point=1, speak=1, moon=1)),
        dict(scene="drivethru", text="Her mouth never moved.", cam=[1.8, 1.92, 0.6, 0.45], p=dict(_DT, wide=[0.0, 1.0])),
        dict(scene="drivethru", text="It whispered... one for the one under your seat.", cam=[1.1, 1.2, 0.5, 0.55], fx=["shake"],
             sfx=["speaker"], p=dict(_DT, view="floor", fingers=[0.0, 1.0])),
        dict(scene="drivethru", text="Do I look down... or drive away?", cam=[1.35, 1.42, 0.42, 0.45], keep=DT_KEEP, fx=["red"],
             p=dict(_DT, speak=0.4, throat=1, wide=1, flick=0.3), hold=0.4),
    ])
STORIES.append(DRIVETHRU)   # added 2026-12-28 10:29 (prepped: scene + stills); render after Wave Back posts (11:29+), for 14:29 if Marco P2 is not due

# ------------------------------------------------------------------ Reel 95 Goodnight Notes (2026-12-28 12:29 run): fresh Part 1, new location
# (our living room at 2 AM, seen from the couch: the old upright piano across the room under its little brass lamp). Family ritual:
# every night Mom plays three goodnight notes and I hum the fourth from bed. Tonight we both fell asleep on the couch; Mom is asleep
# right beside me in frame 1 (the proof) while the three keys sink by themselves; then the fourth note is hummed from INSIDE the
# piano, in my voice, and the lid starts to lift. Scene `piano` + bed `house` + sfx `piano3` / `hum4`. Hook formula dont-asleep-but
# (35.4 % hold, n=15; run of 1 after Drive-Thru's only-knows): hookscore 85.6. Vote CLOSE THE LID / WAKE MOM.
_PN = dict(lamp=1.0)
PN_KEEP = (130, 880, 780, 1270)     # the sinking keys + Mom's sleeping face
GOODNIGHT = dict(
    slug="95-goodnight-notes", part=1, style="noir", title="Goodnight Notes", series="GOODNIGHT NOTES, PART 1", amb="house", amb_map=True, end=3.0,
    choice=(("CLOSE THE LID", "close"), ("WAKE MOM", "wake")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment close the lid, or wake Mom. Follow for Part 2.",
    shots=[
        dict(scene="piano", hook="Don't hum along. Mom's asleep, but her piano is playing.", card="MOM'S ASLEEP. THE PIANO ISN'T.",
             card_y=400, cam=[1.32, 1.36, 0.47, 0.62], keep=PN_KEEP, sfx=["piano3"], p=dict(_PN, keys3=1, ring=1)),
        dict(scene="piano", text="Every night she plays three notes... and I hum the fourth.", cam=[1.25, 1.35, 0.38, 0.55],
             sfx=["piano3"], p=dict(_PN, play=1, warm=1, keys3=1, ring=0.6)),
        dict(scene="piano", text="Tonight we fell asleep on the couch.", cam=[1.5, 1.6, 0.72, 0.72], p=dict(_PN)),
        dict(scene="piano", text="At two, the keys went down... by themselves.", cam=[1.0, 1.1, 0.5, 0.5], sfx=["piano3"],
             p=dict(_PN, view="keys", keys3=1)),
        dict(scene="piano", text="Then someone hummed the fourth note... from inside the piano.", cam=[1.6, 1.75, 0.32, 0.38], flash=True,
             sfx=["sting", "hum4"], p=dict(_PN, lid=[0.0, 0.35], glint=1)),
        dict(scene="piano", text="In my voice.", cam=[1.1, 1.2, 0.5, 0.5], fx=["shake"], p=dict(_PN, view="lid", lid=[0.3, 1.0], fingers=[0.0, 1.0], glint=1)),
        dict(scene="piano", text="Do I close the lid... or wake Mom?", cam=[1.32, 1.36, 0.47, 0.62], keep=PN_KEEP, fx=["red"],
             p=dict(_PN, lid=0.5, fingers=0.6, glint=1, lamp=0.8), hold=0.4),
    ])
STORIES.append(GOODNIGHT)   # added 2026-12-28 12:29 (prepped: scene + sfx + stills); render 13:29-16:29 after Drive-Thru posts at 14:29, for 17:29

# ------------------------------------------------------------------ Reel 96 Strike (2026-12-28 15:29 run): fresh Part 1, new location
# (the STARLITE, a small-town bowling alley after closing, lane nine). Family ritual: every Sunday after closing Grandpa blows on his
# red ball for luck and I roll our last frame. Tonight the lane is dark past the foul line: the ball rolls into the black, no pins,
# no crash; the return rumbles and his ball comes back with three grey fingers hooked out of its holes, while Grandpa stands right
# beside me holding his shoes (the proof, in frame 1); then lane nine says "your turn" in his voice. Scene `lanes` + bed `alley` +
# sfx `ballroll` / `return_clunk`. Hook formula dont-other (hookscore 84.4, fingers visible in frame 1). Vote ROLL IT BACK / RUN.
_LN = dict(light=1.0)
LN_KEEP = (170, 560, 820, 1330)    # ball + fingers + Grandpa's face (= noir.LN_KEEP)
STRIKE = dict(
    slug="96-strike", part=1, style="noir", title="Strike", series="STRIKE, PART 1", amb="alley", amb_map=True, end=3.0,
    choice=(("ROLL IT BACK", "roll"), ("RUN", "run")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment roll it back, or run. Follow for Part 2.",
    shots=[
        dict(scene="lanes", hook="Don't roll it. Grandpa's right here, but fingers are in his ball.", card="THOSE AREN'T GRANDPA'S FINGERS",
             card_y=1480, cam=[1.32, 1.37, 0.52, 0.58], keep=LN_KEEP, p=dict(_LN, fingers=1, flex=1, look=0.3)),
        dict(scene="lanes", text="Sundays after closing, Grandpa blows on his ball... I roll it.",
             cam=[1.3, 1.42, 0.62, 0.42], p=dict(_LN, held=1, warm=1)),
        dict(scene="lanes", text="Tonight, lane nine was dark past the foul line.", cam=[1.0, 1.12, 0.5, 0.5], sfx=["ballroll"],
             p=dict(_LN, view="lane", roll=[0.0, 1.0])),
        dict(scene="lanes", text="No pins. No crash.", cam=[1.25, 1.4, 0.48, 0.36], p=dict(_LN, view="lane", flick=0.2)),
        dict(scene="lanes", text="Then his ball came back...", cam=[1.0, 1.1, 0.5, 0.55], sfx=["return_clunk"],
             p=dict(_LN, view="return", rise=[0.0, 1.0], rumble=[1.0, 0.0])),
        dict(scene="lanes", text="with three grey fingers in it.", cam=[1.25, 1.4, 0.5, 0.5], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(_LN, view="return", fingers=[0.0, 1.0], flex=1)),
        dict(scene="lanes", text="Grandpa was right beside me.", cam=[1.5, 1.62, 0.74, 0.45],
             p=dict(_LN, fingers=1, look=[0.0, 1.0])),
        dict(scene="lanes", text="And lane nine said, in his voice... your turn.", cam=[1.6, 1.9, 0.48, 0.34], fx=["shake"],
             p=dict(_LN, view="lane", eyes=[0.0, 1.0])),
        dict(scene="lanes", text="Roll it back... or run?", cam=[1.32, 1.37, 0.52, 0.58], keep=LN_KEEP, fx=["red"],
             p=dict(_LN, fingers=1, flex=1, look=1, eyes=0.7, flick=0.3), hold=0.4),
    ])
STORIES.append(STRIKE)   # added 2026-12-28 15:29 (prepped: scene + sfx + stills); render after Goodnight Notes posts at 17:29, for 20:29


# 97 Shadow Dog Part 1 (2026-12-28 18:29 run; fresh Part 1 for the Dec 29 02:29 slot). Winning shape: a private family ritual
# something else knows. Every night Mom pulls in, Dad steps into our headlights and makes a shadow dog on the garage door. Tonight
# Dad's on the night shift... and the dog is already on the door, with nobody in the light. NEW noir scene `garage` (one source =
# our headlights), bed `driveway`. Hook formula dont-away (best hold 38.2 %), hookscore 84.4. Vote LIGHTS OFF / KEEP THEM ON.
_GD = dict(lights=1.0)
GD_KEEP = (150, 360, 780, 900)    # garage door dog + Mom's head
SHADOW = dict(
    slug="97-shadow-dog", part=1, style="noir", title="Shadow Dog", series="SHADOW DOG, PART 1", amb="driveway", amb_map=True, end=3.0,
    choice=(("LIGHTS OFF", "off"), ("KEEP THEM ON", "on")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment lights off, or keep them on. Follow for Part 2.",
    shots=[
        dict(scene="garage", hook="Don't kill the headlights. Dad's at work, but his shadow's home.", card="NOBODY'S MAKING THAT SHADOW",
             card_y=1480, cam=[1.32, 1.38, 0.52, 0.38], keep=GD_KEEP, p=dict(_GD, dog=1, mouth=0.15)),
        dict(scene="garage", text="When Mom pulls in, Dad steps into our headlights...", cam=[1.15, 1.28, 0.5, 0.4], sfx=["steps"],
             p=dict(_GD, dad=[0.0, 1.0], warm=1)),
        dict(scene="garage", text="and makes a shadow dog on the garage door.", cam=[1.0, 1.1, 0.5, 0.5],
             p=dict(_GD, view="door", dog=[0.0, 1.0], mouth=[0.0, 0.5], warm=1)),
        dict(scene="garage", text="Tonight, Dad's on the night shift.", cam=[1.45, 1.28, 0.5, 0.62], p=dict(_GD, view="door")),
        dict(scene="garage", text="Mom pulled in. Nobody stepped into the lights...", cam=[1.0, 1.25, 0.5, 0.36], p=dict(_GD)),
        dict(scene="garage", text="but the dog was already there.", cam=[1.15, 1.3, 0.5, 0.5], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(_GD, view="door", dog=[0.0, 1.0])),
        dict(scene="garage", text="Then its mouth opened...", cam=[1.3, 1.45, 0.55, 0.45], sfx=["growl"],
             p=dict(_GD, view="door", dog=1, mouth=[0.0, 1.0])),
        dict(scene="garage", say="Welcome home.", voice="mimic", cam=[1.95, 2.05, 0.6, 0.44], fx=["red"],
             p=dict(_GD, view="door", dog=1, mouth=[1.0, 0.2], turn=[0.0, 0.6])),
        dict(scene="garage", text="Mom reached for the lights.", cam=[1.3, 1.4, 0.3, 0.55], sfx=["click"],
             p=dict(_GD, dog=1, turn=0.6, reach=[0.0, 1.0])),
        dict(scene="garage", text="Lights off... or keep them on?", cam=[1.32, 1.38, 0.52, 0.38], keep=GD_KEEP, fx=["red"],
             p=dict(_GD, dog=1, turn=0.6, reach=1, flick=0.3), hold=0.4),
    ])
STORIES.append(SHADOW)   # added 2026-12-28 18:29 (prepped: scene + bed + story; stills next); render after Marco P2 posts (20:29+), for Dec 29 02:29

# 2026-12-28 21:29 run: Reel 98 "Fire Pit" (fresh Part 1 for the Dec 29 05:29 slot). Grandpa's call-and-response ending at our
# backyard fire pit ("Who's standing in the trees?" / we all yell "Nobody!"); tonight, before we can yell, something in the trees
# answers "Me." in Grandpa's voice while his mouth is still open, and the fire leans toward the trees. NEW location + scene `firepit`
# (one source = the fire), bed `firepit`, voice `grandpa_mimic`. Hook dont-other 92.6. Vote YELL NOBODY / RUN INSIDE.
_FP = dict(fire=1.0)
FP_KEEP = (150, 400, 820, 1000)    # Grandpa's face + the thing between the pines
FIREPIT = dict(
    slug="98-fire-pit", part=1, style="noir", title="Fire Pit", series="FIRE PIT, PART 1", amb="firepit", amb_map=True, end=3.0,
    choice=(("YELL NOBODY", "nobody"), ("RUN INSIDE", "run")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment yell nobody, or run inside. Follow for Part 2.",
    shots=[
        dict(scene="firepit", hook="Don't look behind Grandpa. His story's not done, but the trees answered.", card="THE TREES ANSWERED FOR US",
             card_y=1460, cam=[1.28, 1.34, 0.5, 0.5], keep=FP_KEEP, p=dict(_FP, thing=1, eyes=1, talk=1, hands=0.6)),
        dict(scene="firepit", text="Grandpa ends every fire pit story the same way.", cam=[1.1, 1.22, 0.42, 0.6],
             p=dict(_FP, talk=1, hands=[0.2, 1.0], warm=1)),
        dict(scene="firepit", say="Who's in the trees?", voice="grandpa", cam=[1.7, 1.8, 0.3, 0.52],
             p=dict(_FP, hands=1, mopen=[0.0, 0.8], warm=1)),
        dict(scene="firepit", text="We all yell... nobody.", cam=[1.25, 1.35, 0.56, 0.68], sfx=["fireburst"],
             p=dict(_FP, flare=[1.0, 0.0], hands=1, talk=0.5, warm=1)),
        dict(scene="firepit", text="Tonight, before we could yell...", cam=[1.4, 1.55, 0.5, 0.42], p=dict(_FP, view="trees")),
        dict(scene="firepit", text="something in the trees answered.", cam=[1.15, 1.3, 0.52, 0.4], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(_FP, view="trees", thing=[0.0, 1.0], eyes=[0.0, 1.0])),
        dict(scene="firepit", say="Me.", voice="grandpa_mimic", cam=[2.1, 2.2, 0.52, 0.33], fx=["red"],
             p=dict(_FP, view="trees", thing=1, eyes=1)),
        dict(scene="firepit", text="In Grandpa's voice. His mouth was still open.", cam=[1.7, 1.85, 0.3, 0.52],
             p=dict(_FP, mopen=1, look=[0.0, 1.0])),
        dict(scene="firepit", text="The fire leaned toward the trees.", cam=[1.2, 1.32, 0.62, 0.62], sfx=["whoosh"],
             p=dict(_FP, mopen=1, look=1, thing=1, eyes=1, lean=[0.0, 1.0])),
        dict(scene="firepit", text="Yell nobody... or run inside?", cam=[1.28, 1.34, 0.5, 0.5], keep=FP_KEEP, fx=["red"],
             p=dict(_FP, thing=1, eyes=1, mopen=1, look=1, lean=1), hold=0.4),
    ])
STORIES.append(FIREPIT)   # added 2026-12-28 21:29 (prepped: scene + bed + voice + story; stills next); render once backlog < 2 (after Strike posts 23:29), for Dec 29 05:29

# ------------------------------------------------------------------ Reel 99 Lights Down, Part 1 (2026-12-29 03:29 run; fresh Part 1 for the Dec 29 11:30 slot)
# Seasonal (the week after Christmas = lights come down). Dad visible + in motion on the ladder (audit lane); the thing knows our
# ritual and joins it physically (no voice mimic: Fire Pit, posting 05:30, already uses a voice answer). New place: front roofline.
_RL = dict(wound=0.6)
LIGHTSDOWN = dict(
    slug="99-lights-down", part=1, style="noir", title="Lights Down", series="LIGHTS DOWN, PART 1", amb="snowpath", amb_map=True, end=3.0,
    choice=(("TAKE THE LIGHTS", "take"), ("YELL FOR DAD", "yell")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment take the lights, or yell for Dad. Follow for Part 2.",
    shots=[
        dict(scene="roofline", hook="Only your dad hands down the Christmas lights. Tonight his hands were empty.", card="DAD'S HANDS WERE EMPTY",
             card_y=1180, cam=[1.30, 1.36, 0.66, 0.40], p=dict(_RL, blow=1, hand=1, loop=1)),
        dict(scene="roofline", text="Every year, Dad takes the roof lights down.", cam=[1.05, 1.15, 0.45, 0.55],
             p=dict(_RL, wound=0.3, warm=1)),
        dict(scene="roofline", say="Got it, kiddo?", voice="dad", cam=[1.7, 1.8, 0.64, 0.40], sfx=["cloth"], p=dict(_RL, look=[0.0, 0.5], warm=1)),
        dict(scene="roofline", text="Got it. Always.", cam=[1.5, 1.6, 0.22, 0.86], sfx=["glass"], p=dict(_RL, look=0.5, wound=[0.4, 0.6], warm=1)),
        dict(scene="roofline", text="Tonight he stopped to warm his hands.", cam=[1.6, 1.7, 0.64, 0.42], sfx=["cloth"], p=dict(_RL, blow=[0.0, 1.0])),
        dict(scene="roofline", text="The next loop... still came down.", cam=[1.45, 1.6, 0.80, 0.42], p=dict(_RL, blow=1, hand=[0.0, 1.0], loop=[0.0, 1.0])),
        dict(scene="roofline", text="A grey hand held it over the gutter.", cam=[1.9, 2.05, 0.86, 0.28], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(_RL, blow=1, hand=1, loop=1, peek=[0.0, 1.0])),
        dict(scene="roofline", text="It let go... and grabbed Dad's ladder.", cam=[1.35, 1.45, 0.70, 0.38], fx=["shake", "red"], sfx=["creak"],
             p=dict(_RL, blow=1, hand=1, loop=1, peek=1, grip=[0.0, 1.0], look=[0.0, 0.6])),
        dict(scene="roofline", text="Take the lights... or yell for Dad?", cam=[1.30, 1.36, 0.66, 0.40], fx=["red"],
             p=dict(_RL, blow=1, hand=1, peek=1, grip=1, look=0.6), hold=0.4),
    ])
STORIES.append(LIGHTSDOWN)   # added 2026-12-29 03:29 (prepped: scene + story + stills r1); render after Fire Pit posts (05:29+) for the 11:30 slot

# ------------------------------------------------------------------ Reel 100 Whip, Part 1 (2026-12-29 07:29 run; fresh Part 1 for the ~14:30 slot)
# Big sister Nora's crack-the-whip count on a frozen pond in the woods (warming-hut lights). I'm always four, always last. Tonight I
# don't fly off: a bare grey hand from a crack in the ice holds my mitten, and the recount gets a "five" from under my skates.
# Shape = top 3 (a trusted family member VISIBLE and IN MOTION running a private ritual; the thing joins the ritual). No voice mimic.
_PD = dict(hut=1.0)
WHIP = dict(
    slug="100-whip", part=1, style="noir", title="Whip", series="WHIP, PART 1", amb="rink", amb_map=True, end=3.0,
    choice=(("LOOK BACK", "look"), ("SKATE FASTER", "skate")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment look back, or skate faster. Follow for Part 2.",
    shots=[
        dict(scene="pond", hook="Don't look back. Your sister's way up front, but a hand grabbed yours.", card="I'M LAST. SOMETHING HELD ON.",
             card_y=1060, cam=[1.32, 1.40, 0.62, 0.70], p=dict(_PD, hand=1, crack=1)),
        dict(scene="pond", text="Every winter, Nora leads our chain. I'm always last.", cam=[1.02, 1.10, 0.5, 0.42],
             sfx=["snow_swish"], p=dict(_PD, warm=1)),
        dict(scene="pond", say="Count off!", voice="sister", cam=[2.2, 2.35, 0.78, 0.40], p=dict(_PD, look=[0.0, 1.0], call=[0.0, 1.0], warm=1)),
        dict(scene="pond", text="She yells whip... I fly off.", cam=[1.1, 1.25, 0.5, 0.55], fx=["shake"], sfx=["whoosh"],
             p=dict(_PD, whip=[0.0, 1.0])),
        dict(scene="pond", text="Tonight, I didn't fly.", cam=[1.45, 1.6, 0.62, 0.80], sfx=["ice_crack"], p=dict(_PD, whip=1, crack=[0.0, 0.6])),
        dict(scene="pond", text="A grey hand had mine... from the ice.", cam=[2.0, 2.15, 0.70, 0.86], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(_PD, whip=1, crack=1, hand=[0.0, 1.0])),
        dict(scene="pond", text="Nora counted again... one, two, three, four.", cam=[2.0, 2.1, 0.78, 0.40], sfx=["ice_thump1"],
             p=dict(_PD, whip=1, crack=1, hand=1, look=[0.0, 1.0], call=1)),
        dict(scene="pond", say="Five.", voice="monster", cam=[1.8, 1.95, 0.40, 0.84], fx=["red"], p=dict(_PD, whip=1, crack=1, hand=1, look=1, under=[0.0, 1.0])),
        dict(scene="pond", text="Look back... or skate faster?", cam=[1.32, 1.38, 0.62, 0.70], fx=["red"],
             p=dict(_PD, hand=1, crack=1, under=1, look=1), hold=0.4),
    ])
STORIES.append(WHIP)   # added 2026-12-29 07:29 (prepped: pond scene + story + stills r1); render after Marco P3 posts (08:29+) for the ~14:30 slot

_SH = dict(walk=1.0, night=1.0)
DUCK = dict(
    slug="101-duck", part=1, style="noir", title="Duck", series="DUCK, PART 1", amb="house", amb_map=True, end=3.0,
    choice=(("DUCK", "duck"), ("YELL FOR MOM", "yell")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment duck, or yell for Mom. Follow for Part 2.",
    shots=[
        dict(scene="shoulders", hook="Don't look up. Dad's carrying you, but the doorway is holding on.", card="SOMETHING'S HOLDING MY DOORFRAME",
             card_y=1150, cam=[1.32, 1.40, 0.50, 0.22], p=dict(_SH, fingers=1, eyes=1, look=0.35)),
        dict(scene="shoulders", text="Every night, Dad carries me up to bed, and at my door...", cam=[0.95, 1.04, 0.5, 0.45],
             sfx=["steps_slow"], p=dict(_SH, walk=[0.0, 0.45], stride=1, hall=1, warm=1)),
        dict(scene="shoulders", say="Duck!", voice="dad", cam=[1.55, 1.65, 0.5, 0.30], sfx=["cloth"], p=dict(_SH, hall=1, warm=1, duck=[0.0, 1.0])),
        dict(scene="shoulders", text="Tonight, the hall was dark. Dad said duck...", cam=[1.1, 1.22, 0.5, 0.40], sfx=["steps_slow"],
             p=dict(_SH, walk=[0.5, 1.0], stride=1)),
        dict(scene="shoulders", text="...and I looked up.", cam=[1.2, 1.3, 0.5, 0.30], p=dict(_SH, look=[0.0, 0.4])),
        dict(scene="shoulders", text="Long grey fingers were wrapped over my doorframe.", cam=[1.9, 2.05, 0.46, 0.16], flash=True,
             fx=["shake"], sfx=["sting"], p=dict(_SH, look=0.4, fingers=[0.0, 1.0])),
        dict(scene="shoulders", text="Dad stepped back. The fingers followed... one knuckle at a time.", cam=[1.5, 1.6, 0.48, 0.22],
             sfx=["creak", "knock"], p=dict(_SH, walk=[1.0, 0.86], look=0.4, fingers=1, follow=[0.0, 1.0], eyes=[0.0, 1.0])),
        dict(scene="shoulders", text="Do I duck... or yell for Mom?", cam=[1.32, 1.38, 0.50, 0.22], fx=["red"],
             p=dict(_SH, fingers=1, follow=1, eyes=1, look=0.35), hold=0.4),
    ])
STORIES.append(DUCK)   # added 2026-12-29 11:29 (shoulders scene + story; stills r1); render after Whip posts (14:29+) for the ~17:30 slot

# ------------------------------------------------------------------ Marco Part 4 (2026-12-29 14:29 run): serial part 4, new place in the lodge
# (the OUTDOOR pool, frozen solid, snow falling). Branch KEEP HOLDING written as default (P3 vote 0-0 at 6 h); if LET GO wins by the
# render run, swap shot 2 to ALT_LETGO. The copy walks me outside; the real Dad is pressed up under the ice. New impossible thing, no
# resolution, new binary. Scene `icepool` (new). Hook dont-other 93.8 STRONG (hookvariety run of 2 OK).
_IPD = dict(view="down", face=1, eyes=1, palms=1)
MARCO4_ALT_LETGO = "I let go. His cold fingers took my hand right back."
MARCO4 = dict(
    slug="91-marco", part=4, style="noir", title="Marco, Part 4", series="MARCO, PART 4", amb="ice", amb_map=True, end=3.0,
    choice=(("SAY POLO", "polo"), ("BREAK THE ICE", "break")), ask_foot="THE WINNER DECIDES PART 5",
    outro="Comment say Polo, or break the ice. Follow for Part 5.",
    shots=[
        dict(scene="icepool", hook="Don't say Polo. Dad's holding your hand, but he's under the ice.", card="DAD'S UNDER THE ICE",
             card_y=1180, cam=[1.32, 1.40, 0.5, 0.42], p=dict(_IPD, hand=1)),
        dict(scene="icepool", text="I kept holding his cold hand.", cam=[1.15, 1.25, 0.3, 0.8], sfx=["cloth"], p=dict(view="wide", walk=0.0, hand=1, breath=1)),
        dict(scene="icepool", text="He walked me outside, to the frozen pool.", cam=[0.95, 1.05, 0.45, 0.45], sfx=["steps_snow"],
             p=dict(view="wide", walk=[0.0, 1.0], hand=1, breath=1)),
        dict(scene="icepool", text="He stopped at the edge and whispered...", cam=[1.1, 1.2, 0.4, 0.6], p=dict(view="wide", walk=1, hand=1, face=[0.0, 0.5])),
        dict(scene="icepool", say="Marco.", voice="dad", cam=[1.5, 1.6, 0.35, 0.78], p=dict(view="wide", walk=1, hand=1, face=0.5, breath=1)),
        dict(scene="icepool", text="Under the ice... Dad's face pressed up at me.", cam=[1.25, 1.4, 0.5, 0.42], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(view="down", face=[0.0, 1.0], eyes=0, palms=[0.3, 1.0])),
        dict(scene="icepool", text="Red goggle mark. Eyes open. He knocked twice.", cam=[1.6, 1.75, 0.5, 0.40], sfx=["ice_thump"],
             p=dict(_IPD, eyes=[0.0, 1.0], knock=0.30)),
        dict(scene="icepool", text="Do I say Polo... or break the ice?", cam=[1.32, 1.38, 0.5, 0.42], fx=["red"],
             p=dict(_IPD, hand=1, crack=[0.0, 0.5]), hold=0.4),
    ])
STORIES.append(MARCO4)   # added 2026-12-29 14:29 (icepool scene + story; stills next); render ~17:29-18:29 for the ~20:30 slot

# ------------------------------------------------------------------ Feet Up Part 1 (2026-12-29 16:29 run): fresh Part 1 for the ~23:30 slot.
# Plan's "Grandpa at the train crossing" slot, re-shaped away from Wave Back's mirror-twin wave: the real kids' superstition (feet up,
# hands on the roof over the tracks) as Grandpa's own ritual; Grandpa visible and moving (yells, grips the wheel); the impossibility is
# SEEN in frame 1 (two long grey hands pressed on the headliner, his ring on one, while his own hands are on the wheel). Hook dont-other
# 84.2 STRONG (hookvariety run of 2 OK). New scene `crossing` (red flashers = the one source) + amb `crossing` + sfx `roof_press`.
_CRP = dict(train=1, gate=1, mine=1, feet=1)
FEETUP = dict(
    slug="102-feet-up", part=1, style="noir", title="Feet Up", series="FEET UP, PART 1", amb="crossing", amb_map=True, end=3.0,
    choice=(("FEET DOWN", "down"), ("KEEP THEM UP", "up")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment feet down, or keep them up. Follow for Part 2.",
    shots=[
        dict(scene="crossing", hook="Don't drop your feet. Grandpa's up front, but his hands are on your roof.", card="HIS HANDS ARE ON OUR ROOF",
             card_y=1300, cam=[1.32, 1.40, 0.5, 0.36], p=dict(_CRP, extra=1)),
        dict(scene="crossing", say="Feet up! Hands on the roof!", voice="grandpa", cam=[1.25, 1.45, 0.34, 0.45], p=dict(warm=1, gate=0, yell=[0.0, 1.0])),
        dict(scene="crossing", text="Every crossing, I press my mittens up for luck.", cam=[1.3, 1.4, 0.76, 0.24], sfx=["cloth"],
             p=dict(warm=1, gate=0, mine=[0.0, 1.0], feet=[0.0, 1.0])),
        dict(scene="crossing", text="Tonight... the train never ended.", cam=[1.05, 1.15, 0.5, 0.32],
             p=dict(_CRP, train=[0.0, 1.0])),
        dict(scene="crossing", text="Two more slapped up beside mine.", cam=[1.8, 1.95, 0.52, 0.10], flash=True, fx=["shake"],
             sfx=["roof_press", "sting"], p=dict(_CRP, extra=[0.0, 1.0])),
        dict(scene="crossing", text="Grey and long... with Grandpa's ring.", cam=[2.1, 2.2, 0.60, 0.12], p=dict(_CRP, extra=1)),
        dict(scene="crossing", text="His hands never left the wheel.", cam=[1.8, 1.9, 0.28, 0.62], p=dict(_CRP, extra=1, grip=[0.0, 1.0])),
        dict(scene="crossing", text="In the mirror... he's smiling from the back seat.", cam=[2.2, 2.3, 0.5, 0.215],
             sfx=["creak"], p=dict(_CRP, extra=1, creep=[0.0, 1.0], mface=[0.0, 1.0])),
        dict(scene="crossing", text="Feet down... or keep them up?", cam=[1.32, 1.38, 0.5, 0.36], fx=["red"],
             p=dict(_CRP, extra=1, creep=1, mface=1, look=0.6), hold=0.4),
    ])
STORIES.append(FEETUP)   # added 2026-12-29 16:29 (crossing scene + story; stills r1); render 20:29-22:29 (after Marco P4 posts) for the ~23:30 slot

# ------------------------------------------------------------------ High Five Part 1 (2026-12-29 20:29 run): fresh Part 1 for the ~02:30 slot.
# Holds steer (holds.csv 12-29): trusted person AWAY, visible; copy-of-a-parent shape (Marco). Mom's own ritual at her job: she closes
# Page and Pine Books at the mall at nine, I ride the up escalator, she rides down, we high-five in the middle. Tonight she's counting
# the drawer at her register below (visible in frame 1) while someone in her green apron with her DANA name tag rides down toward me,
# hand up, fingers too long. Hook dont-away 85.6 STRONG (hookvariety run of 2 OK). New scene `escalator` + amb `mall`.
_ESC = dict(mom=1, count=1)
HIGHFIVE = dict(
    slug="103-high-five", part=1, style="noir", title="High Five", series="HIGH FIVE, PART 1", amb="mall", amb_map=True, end=3.0, pron={"dana": "dˈAnə"},
    choice=(("HIGH FIVE", "five"), ("RUN DOWN", "run")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment high five, or run down. Follow for Part 2.",
    shots=[
        dict(scene="escalator", hook="Don't high-five her. Your mom's at work below, but she's coming down.", card="MOM'S DOWNSTAIRS. SO WHO'S THIS?",
             card_y=860, cam=[1.20, 1.28, 0.56, 0.34], p=dict(_ESC, lights=0.25, down=0.68, hand=1, stretch=0.4)),
        dict(scene="escalator", text="She closes the bookstore at nine.", cam=[1.15, 1.25, 0.66, 0.62],
             p=dict(warm=1, mom=1, count=0, fig=0)),
        dict(scene="escalator", text="I go up, she comes down, we high-five.", cam=[1.3, 1.4, 0.5, 0.34], sfx=["snap"],
             p=dict(warm=1, mom=0, down=[0.3, 0.75], hand=[0.0, 1.0])),
        dict(scene="escalator", text="Tonight she stayed to count the drawer.", cam=[1.6, 1.7, 0.70, 0.62],
             p=dict(_ESC, lights=1, fig=0)),
        dict(scene="escalator", text="The lights clicked off.", cam=[1.05, 1.12, 0.5, 0.36], sfx=["click"],
             p=dict(_ESC, lights=[1.0, 0.0], fig=0)),
        dict(scene="escalator", text="Then... someone in Mom's green apron rode down at me.", cam=[1.5, 1.65, 0.6, 0.28], flash=True, fx=["shake"],
             sfx=["sting"], p=dict(_ESC, lights=0, down=[0.0, 0.6], hand=[0.0, 1.0], fig=1)),
        dict(scene="escalator", text="Her name tag said Dana. Mom's name.", cam=[1.05, 1.12, 0.5, 0.40], p=dict(view="close", hand=[0.4, 1.0])),
        dict(scene="escalator", text="But she was still below... counting.", cam=[1.9, 2.0, 0.71, 0.63], p=dict(_ESC, lights=0, down=0.6, hand=1)),
        dict(scene="escalator", text="Its fingers kept growing.", cam=[1.1, 1.2, 0.5, 0.45], sfx=["creak"],
             p=dict(view="close", hand=1, stretch=[0.0, 1.0], mitt=[0.0, 0.5])),
        dict(scene="escalator", text="High five... or run back down?", cam=[1.20, 1.26, 0.56, 0.34], fx=["red"],
             p=dict(_ESC, lights=0, down=0.68, hand=1, stretch=0.6, momlook=0.7, mitt=0.3), hold=0.4),
    ])
STORIES.append(HIGHFIVE)   # added 2026-12-29 20:29 (escalator scene + story; stills r1); render after Feet Up posts (23:29) for the ~02:30 slot

# ------------------------------------------------------------------ Chair Count Part 1 (2026-12-29 22:29 run): fresh Part 1 for the ~05:30 slot.
# plan.md Tue slate (1) "Dad's ski-lift chair count at night", shaped by holds.csv 12-29: trusted person AWAY but VISIBLE (dont-away
# holds best), parent's own ritual, the copy SEEN in frame 1. Dad rides the chair ahead, turned around, and we count the towers out
# loud; on the last chair up, Dad's voice counts from the empty chair behind me while Dad's mouth is shut. New scene `skilift` (the
# night-ski floodlight = the one source; towers slide past on a 4 s clock) + amb `skilift` (wind, rope hum, sheave rattle on the
# tower clock). Vote COUNT BACK / STAY QUIET.
_SLP = dict(copy=1, turn=1)
CHAIRCOUNT = dict(
    slug="104-chair-count", part=1, style="noir", title="Chair Count", series="CHAIR COUNT, PART 1", amb="skilift", amb_map=True, end=3.0,
    choice=(("COUNT BACK", "count"), ("STAY QUIET", "quiet")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment count back, or stay quiet. Follow for Part 2.",
    shots=[
        dict(scene="skilift", hook="Don't count back. Dad's on the chair ahead, but he's counting behind you.", card="DAD'S AHEAD. WHO'S BEHIND ME?",
             card_y=330, cam=[1.26, 1.32, 0.42, 0.64], p=dict(_SLP, cmouth=1, stare=1, meturn=1)),
        dict(scene="skilift", say="Tower one!", voice="dad", cam=[1.5, 1.6, 0.66, 0.50], p=dict(warm=1, copy=0, turn=1, wave=1, count=1, num=1)),
        dict(scene="skilift", text="Every run, Dad takes the chair ahead. We count out loud.", cam=[1.15, 1.25, 0.55, 0.55],
             p=dict(warm=1, copy=0, turn=[0.3, 1.0], wave=[0.0, 1.0], count=1, num=4)),
        dict(scene="skilift", text="Tonight we got the last chair. Nobody behind us.", cam=[1.25, 1.35, 0.32, 0.72], sfx=["click"],
             p=dict(copy=0, turn=1, lights=[1.0, 0.0], num=6)),
        dict(scene="skilift", text="At tower seven... Dad's voice counted from behind me.", cam=[1.45, 1.6, 0.36, 0.70], flash=True, fx=["shake"],
             sfx=["sting"], p=dict(copy=[0.0, 1.0], cmouth=1, turn=1, meturn=[0.0, 1.0], num=7)),
        dict(scene="skilift", text="Dad was ahead... mouth shut, staring past me.", cam=[1.9, 2.0, 0.70, 0.46], p=dict(_SLP, stare=[0.0, 1.0], num=7)),
        dict(scene="skilift", text="It had his orange jacket. His goggles.", cam=[1.05, 1.12, 0.5, 0.45], p=dict(view="close", cmouth=0.2)),
        dict(scene="skilift", text="Now it says each number... before Dad does.", cam=[1.5, 1.7, 0.5, 0.74], sfx=["creak"],
             p=dict(view="close", lean=[0.0, 1.0], cmouth=[0.2, 1.0])),
        dict(scene="skilift", text="Count back... or stay quiet?", cam=[1.26, 1.30, 0.42, 0.64], fx=["red"],
             p=dict(_SLP, cmouth=1, stare=1, meturn=1, lean=0.7, num=8), hold=0.4),
    ])
STORIES.append(CHAIRCOUNT)   # added 2026-12-29 22:29 (skilift scene + story; stills r1); render after Feet Up posts (23:29) for the ~05:30 slot

# ------------------------------------------------------------------ Marco Part 5 (2026-12-30 03:29 run): serial part 5 for the ~08:30 slot.
# P4 vote SAY POLO / BREAK THE ICE was 0-0 at 7 h: default branch BREAK THE ICE (the active one; P4's crack already ran toward my toes).
# Same frozen outdoor pool, new look: the ice broken open into black water (icepool `hole`), the real Dad's wet hand comes up and grabs
# my ankle (`grip`) while the cold copy still holds my hand; both say the same line in the same voice; both pull (`tug`). New impossible
# thing, no resolution, a simple binary (which hand). Serial is flattening (P3 128 / P4 141 v): this part is written to work as the
# season cliffhanger if P5 also lands under the median. If SAY POLO wins by the render run, swap shot 2 text to MARCO5_ALT_POLO.
_IP5 = dict(view="down", hand=1, crack=1)
MARCO5_ALT_POLO = "I said Polo. The ice cracked right under my feet."
MARCO5 = dict(
    slug="91-marco", part=5, style="noir", title="Marco, Part 5", series="MARCO, PART 5", amb="ice", amb_map=True, end=3.0, pron={"stomped": "stˈɑmpt"},
    choice=(("COLD HAND", "cold"), ("WET HAND", "wet")), ask_foot="THE WINNER DECIDES PART 6",
    outro="Comment cold hand, or wet hand. Follow for Part 6.",
    shots=[
        dict(scene="icepool", hook="Don't pick wrong. Dad's in the water, but he's holding your hand.", card="WHICH ONE IS DAD?",
             card_y=380, cam=[1.32, 1.40, 0.5, 0.55], p=dict(_IP5, hole=1, grip=1, tug=1, wface=1)),
        dict(scene="icepool", text="I didn't say Polo.", cam=[1.15, 1.25, 0.3, 0.8], sfx=["cloth"], p=dict(view="wide", walk=1, hand=1, breath=1, face=0.5)),
        dict(scene="icepool", text="I stomped till the ice broke.", cam=[1.25, 1.35, 0.5, 0.6], fx=["shake"], sfx=["ice_crack"],
             p=dict(_IP5, face=1, eyes=1, palms=1, hole=[0.0, 0.7])),
        dict(scene="icepool", text="Black water... and Dad's face was gone.", cam=[1.35, 1.45, 0.5, 0.5], p=dict(_IP5, hole=[0.7, 1.0])),
        dict(scene="icepool", text="A wet hand grabbed my ankle.", cam=[1.5, 1.65, 0.6, 0.72], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(_IP5, hole=1, grip=[0.0, 1.0])),
        dict(scene="icepool", say="Let go of him!", voice="dad", cam=[1.3, 1.4, 0.5, 0.5], p=dict(_IP5, hole=1, grip=1, wface=[0.0, 1.0])),
        dict(scene="icepool", text="The cold one said it... same voice.", cam=[1.8, 1.9, 0.25, 0.78], sfx=["cloth"], p=dict(_IP5, hole=1, grip=1, wface=1)),
        dict(scene="icepool", text="Now they're both pulling.", cam=[1.2, 1.3, 0.5, 0.62], p=dict(_IP5, hole=1, grip=1, wface=1, tug=[0.0, 1.0])),
        dict(scene="icepool", text="Cold hand... or wet hand?", cam=[1.32, 1.38, 0.5, 0.55], fx=["red"], p=dict(_IP5, hole=1, grip=1, tug=1, wface=1), hold=0.4),
    ])
STORIES.append(MARCO5)   # added 2026-12-30 03:29 (icepool hole + grip; stills r1); render after Chair Count posts (05:29+) for the ~08:30 slot

# ------------------------------------------------------------------ Thumbs Up Part 1 (2026-12-30 04:29 run): fresh Part 1 for the ~11:30 slot.
# Holds steer (holds.csv / log 12-30): trusted person BUSY + visible (both hands on the handlebars) and the copy's body part SEEN next
# to the ritual (Feet Up 13-14 s hold, Shadow Dog 12.8). Vehicle/outdoor-at-night. Uncle Ray tows me on an inner tube behind his
# ATV across his snowy farm field (differs from Hold Tight #89: no snowmobile, no lake, no voice; a SEEN thumb, fence line, barn); thumbs up = faster, thumbs down = stop. I give thumbs down; a long grey hand rises from the tube
# behind me, thumb UP, and we go faster. New scene `sledtow` + amb `atvtow`.
_STP = dict(speed=0.9)
THUMBSUP = dict(
    slug="105-thumbs-up", part=1, style="noir", title="Thumbs Up", series="THUMBS UP, PART 1", amb="atvtow", amb_map=True, end=3.0,
    choice=(("THUMBS DOWN", "down"), ("YELL FOR RAY", "yell")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment thumbs down, or yell for Ray. Follow for Part 2.",
    shots=[
        dict(scene="sledtow", hook="Don't give a thumbs up. Ray's ahead, but one's up behind you.", card="RAY'S DRIVING. WHOSE THUMB IS THAT?",
             card_y=300, cam=[1.30, 1.36, 0.62, 0.62], p=dict(_STP, mydown=1, thumb=1, long=0.5)),
        dict(scene="sledtow", text="Uncle Ray tows my tube behind his four-wheeler.", cam=[1.1, 1.2, 0.5, 0.55], p=dict(warm=1, speed=0.6)),
        dict(scene="sledtow", text="Thumbs up, faster. Thumbs down, stop.", cam=[1.3, 1.4, 0.5, 0.5], sfx=["cloth"],
             p=dict(warm=1, speed=0.6, raywave=[0.0, 1.0])),
        dict(scene="sledtow", text="Tonight it got too fast. I gave thumbs down.", cam=[1.2, 1.35, 0.55, 0.70], sfx=["cloth"], p=dict(speed=1.0, mydown=[0.0, 1.0])),
        dict(scene="sledtow", text="His hands stayed on the handlebars.", cam=[1.05, 1.12, 0.5, 0.40], p=dict(view="ray", speed=1.0)),
        dict(scene="sledtow", text="Then... a grey hand rose out of the tube behind me.", cam=[1.4, 1.55, 0.6, 0.60], flash=True, fx=["shake"],
             sfx=["sting"], p=dict(_STP, mydown=1, thumb=[0.0, 1.0])),
        dict(scene="sledtow", text="Pointing up. Way too long.", cam=[1.05, 1.15, 0.55, 0.45], sfx=["creak"],
             p=dict(view="close", thumb=1, long=[0.0, 1.0])),
        dict(scene="sledtow", text="And we went faster.", cam=[1.0, 1.25, 0.5, 0.5], p=dict(speed=1.0, mydown=1, thumb=1, long=1)),
        dict(scene="sledtow", text="Ray hasn't looked back.", cam=[1.1, 1.2, 0.5, 0.42], p=dict(view="ray", speed=1.0)),
        dict(scene="sledtow", text="Thumbs down again... or yell for Ray?", cam=[1.30, 1.34, 0.62, 0.62], fx=["red"],
             p=dict(_STP, mydown=1, thumb=1, long=0.8), hold=0.4),
    ])
STORIES.append(THUMBSUP)   # added 2026-12-30 04:29 (sledtow scene + story; stills r1); render after Chair Count posts (05:29+) for the ~11:30 slot

# ------------------------------------------------------------------ Chair Count Part 2 (2026-12-30 06:29 run): prepped in case P1 clears the 2x bar.
# Chair Count P1 opened 148 v / 13.9 s avg in its first hour (holdsupdate PART2 CHECK: ON PACE for the 278 v bar). P1 vote COUNT BACK /
# STAY QUIET had 0 votes at 1 h: default branch COUNT BACK (the active one); CHAIRCOUNT2_ALT_QUIET swaps shot 1 if STAY QUIET wins.
# Same chairlift, new impossibility: the floodlight blinks and the copy is now in DAD'S chair ahead (skilift `swap`), turned round,
# waving his pole, counting in his voice; the back chair is empty, then the REAL Dad is there in the shadow (`dadback`), whispering.
# The copy is SEEN in frame 1 (holds steer). Vote COUNT ELEVEN / TURN AROUND.
_SL2 = dict(copy=1, swap=1, cwave=1, cmouth=1)
CHAIRCOUNT2_ALT_QUIET = "I stayed quiet. So it counted nine for me."
CHAIRCOUNT2 = dict(
    slug="104-chair-count", part=2, style="noir", title="Chair Count, Part 2", series="CHAIR COUNT, PART 2", amb="skilift", amb_map=True, end=3.0,
    choice=(("COUNT ELEVEN", "count"), ("TURN AROUND", "turn")), ask_foot="THE WINNER DECIDES PART 3",
    outro="Comment count eleven, or turn around. Follow for Part 3.",
    shots=[
        dict(scene="skilift", hook="Don't count with it. Dad's behind you now, but it's in his chair.", card="THAT'S NOT DAD AHEAD.",
             card_y=350, cam=[1.30, 1.36, 0.62, 0.56], p=dict(_SL2, dadback=0.7, num=10)),
        dict(scene="skilift", text="I counted back. I yelled nine.", cam=[1.25, 1.35, 0.30, 0.70],
             p=dict(copy=1, turn=1, meturn=1, cmouth=[1.0, 0.0], stare=1, num=9)),
        dict(scene="skilift", text="The floodlight blinked off... and on.", cam=[1.15, 1.3, 0.45, 0.55], flash=True, fx=["shake"], sfx=["click", "sting"],
             p=dict(copy=1, swap=[0.0, 1.0], meturn=1, num=9)),
        dict(scene="skilift", text="The chair behind me was empty.", cam=[1.45, 1.55, 0.26, 0.74], sfx=["creak"], p=dict(copy=1, swap=1, meturn=1, num=9)),
        dict(scene="skilift", text="It was in Dad's chair. Waving his pole.", cam=[1.55, 1.7, 0.70, 0.46], p=dict(_SL2, cwave=[0.0, 1.0], num=10)),
        dict(scene="skilift", text="It counted ten... in Dad's voice.", cam=[1.05, 1.15, 0.5, 0.45], p=dict(view="close", cmouth=[0.2, 1.0])),
        dict(scene="skilift", say="Kiddo. Don't count with it.", voice="dad", cam=[1.6, 1.75, 0.24, 0.72], sfx=["cloth"],
             p=dict(_SL2, cmouth=0, dadback=[0.0, 1.0], meturn=1, num=10)),
        dict(scene="skilift", text="Tower eleven's coming. It's waiting.", cam=[1.2, 1.35, 0.55, 0.55], sfx=["creak"],
             p=dict(_SL2, dadback=1, cmouth=0.3, lean=[0.0, 1.0], num=10)),
        dict(scene="skilift", text="Count eleven... or turn around?", cam=[1.30, 1.34, 0.62, 0.56], fx=["red"],
             p=dict(_SL2, dadback=0.7, num=10), hold=0.4),
    ])
STORIES.append(CHAIRCOUNT2)   # added 2026-12-30 06:29 (skilift swap + dadback; stills r1); render if P1 reaches 278 v (2x median) -> next slot

# ------------------------------------------------------------------ Goodnight Ice Part 1 (2026-12-30 09:29 run): fresh Part 1 for the ~14:30 slot.
# HOLD STANDOUT steer (holdsupdate 12-30: Chair Count 17.3 s 1.83x, Feet Up 13.6 s 1.44x): trusted adult VISIBLE but BUSY up front
# (Dad driving the ice resurfacer, both hands on the wheel) + the copy's body part SEEN right beside you (grey hands on the rear rail
# next to my mittens) + it does the family line in MY voice. New location (indoor rink after close) + new scene `resurfacer` (rows of rink
# lights clicking off, then the machine's amber beacon = the one source) + amb `arena`. Hook formula dont-other (hookvariety: dont-away
# would be a run of 5). Vote LET GO / HOLD ON.
_RKP = dict(lights=0, hands=1, long=0.4)
GOODNIGHTICE = dict(
    slug="106-goodnight-ice", part=1, style="noir", title="Goodnight Ice", series="GOODNIGHT ICE, PART 1", amb="arena", amb_map=True, end=3.0,
    choice=(("LET GO", "go"), ("HOLD ON", "hold")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment let go, or hold on. Follow for Part 2.",
    shots=[
        dict(scene="resurfacer", hook="Don't yell goodnight. Dad's driving, but someone beside you just did.", card="DAD'S DRIVING. WHOSE HANDS ARE THESE?",
             card_y=330, cam=[1.30, 1.38, 0.60, 0.66], p=dict(_RKP, slide=0.3)),
        dict(scene="resurfacer", text="Dad cleans the rink after closing.", cam=[1.1, 1.2, 0.4, 0.45], p=dict(warm=1)),
        dict(scene="resurfacer", text="Last lap, we both yell goodnight, ice!", cam=[1.3, 1.45, 0.3, 0.45], sfx=["cloth"],
             p=dict(warm=1, dadturn=[0.0, 1.0])),
        dict(scene="resurfacer", text="Tonight the lights clicked off.", cam=[1.05, 1.15, 0.5, 0.3], sfx=["click"], p=dict(lights=[1.0, 0.0])),
        dict(scene="resurfacer", text="Both his hands stayed on the wheel.", cam=[1.1, 1.2, 0.55, 0.55], p=dict(view="dad", lights=0)),
        dict(scene="resurfacer", text="Then... grey hands grabbed the rail by mine.", cam=[1.45, 1.6, 0.62, 0.76], flash=True, fx=["shake"],
             sfx=["sting"], p=dict(lights=0, hands=[0.0, 1.0])),
        dict(scene="resurfacer", text="It yelled goodnight... in my voice.", cam=[1.05, 1.15, 0.55, 0.55], p=dict(view="close", hands=1, long=[0.2, 0.6])),
        dict(scene="resurfacer", text="Dad laughed. He thought it was me.", cam=[1.15, 1.3, 0.5, 0.45], p=dict(view="dad", lights=0, dadturn=[0.0, 1.0])),
        dict(scene="resurfacer", text="Its fingers are sliding closer.", cam=[1.1, 1.2, 0.5, 0.55], sfx=["creak"],
             p=dict(view="close", hands=1, slide=[0.0, 1.0], long=[0.6, 1.0])),
        dict(scene="resurfacer", text="Let go... or hold on?", cam=[1.30, 1.34, 0.60, 0.66], fx=["red"], p=dict(_RKP, slide=0.6, long=0.8), hold=0.4),
    ])
STORIES.append(GOODNIGHTICE)   # added 2026-12-30 09:29 (rink scene + story; stills r1); render after Thumbs Up posts (11:29+) for the ~14:30 slot

# ------------------------------------------------------------------ Rock Paper Part 1 (2026-12-30 12:29 run): fresh Part 1 for the ~17:30 slot.
# HOLD STANDOUT steer (holdsupdate 12-30: Chair Count 17.1 s 1.66x, Feet Up 13.4 s, Marco P5 13.0 s): trusted adult VISIBLE but BUSY
# (Dad driving his pickup in the next lane, watching the light) + the copy's body part SEEN close to me (a long grey hand out from under
# the tarp over our suitcases in his truck bed) + it does Dad's line in Dad's voice ("shoot"). New location + new scene `redlight`
# (two vehicles side by side at a red light; the red signal = the one source). New ritual: rock, paper, scissors through the windows.
# Hook formula dont-away (hookvariety: best hold 38 %; "in the next lane" added as an away place). Vote ROCK / PAPER (what I throw next).
_RPXP = dict(hand=1, scis=1, long=0.5, mine=1, breathe=0.6)
ROCKPAPER = dict(
    slug="107-rock-paper", part=1, style="noir", title="Rock Paper", series="ROCK PAPER, PART 1", amb="tollidle", amb_map=True, end=3.0,
    choice=(("ROCK", "rock"), ("PAPER", "paper")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment rock, or paper. Follow for Part 2.",
    shots=[
        dict(scene="redlight", hook="Don't throw again. Dad's in the next lane, but his truck bed just played.", card="DAD'S DRIVING. WHO'S UNDER HIS TARP?",
             card_y=1180, cam=[1.30, 1.38, 0.36, 0.42], p=dict(_RPXP)),
        dict(scene="redlight", text="Every red light, Dad and I play rock, paper, scissors.", cam=[1.25, 1.4, 0.62, 0.42],
             sfx=["cloth"], p=dict(warm=1, dadturn=1, dadfist=[0.0, 1.0], mine=[0.0, 1.0])),
        dict(scene="redlight", text="On Route 9, I won with paper.", cam=[1.1, 1.2, 0.55, 0.55], p=dict(view="dad", dadturn=1, dadfist=1)),
        dict(scene="redlight", text="Then... a grey hand slid out of his tarp.", cam=[1.40, 1.55, 0.34, 0.40], flash=True, fx=["shake"],
             sfx=["sting"], p=dict(hand=[0.0, 1.0], scis=0, mine=1)),
        dict(scene="redlight", text="It threw scissors... and said shoot, in Dad's voice.", cam=[1.05, 1.15, 0.5, 0.45], p=dict(view="close", hand=1, scis=[0.0, 1.0], long=[0.3, 0.7])),
        dict(scene="redlight", text="Dad's still watching the light.", cam=[1.15, 1.3, 0.5, 0.45], p=dict(view="dad", dadturn=0)),
        dict(scene="redlight", text="Now the tarp is breathing.", cam=[1.1, 1.2, 0.5, 0.55], sfx=["cloth"],
             p=dict(view="close", hand=1, scis=1, long=[0.7, 1.0], breathe=1)),
        dict(scene="redlight", text="Rock... or paper?", cam=[1.30, 1.34, 0.36, 0.42], fx=["red"], p=dict(_RPXP, long=0.9), hold=0.4),
    ])
STORIES.append(ROCKPAPER)   # added 2026-12-30 12:29 (redlight scene + story; stills r1); render after Goodnight Ice posts (14:29+) for the ~17:30 slot


# ------------------------------------------------------------------ Marco Part 6 (2026-12-30 15:29 run): serial part for the ~20:30 slot.
# Branch: WET HAND (P5 vote WET HAND 1 / COLD HAND 0, lolo_213414). Serial rule (plan.md 12-28): one serial part ~every 12 h; P4 147 /
# P5 ~145 v are above the ~140 median, so the serial continues. New place in the lodge (2nd-floor hall, scene `icehall` + amb
# `hotelhall`), new impossible thing: the cold copy lets go and sinks, the REAL Dad carries me inside, warm and real; then the copy
# peeks out from behind the ice machine and whispers Marco in MY voice, and Dad answers Polo out of habit. Copy SEEN (hold steer).
# No resolution; vote SHUSH DAD / SAY MARCO. If COLD HAND wins before the render, swap shot 1 text to MARCO6_ALT_COLD.
_IP6 = dict(view="down", hole=1, grip=1, wface=1)
_IH6 = dict(fingers=1, peek=0.8, long=0.5, walk=0.6)
MARCO6_ALT_COLD = "I let go of the wet hand. It sank."
MARCO6 = dict(
    slug="91-marco", part=6, style="noir", title="Marco, Part 6", series="MARCO, PART 6", amb="hotelhall", amb_map=True, end=3.0,
    choice=(("SHUSH DAD", "shush"), ("SAY MARCO", "marco")), ask_foot="THE WINNER DECIDES PART 7",
    outro="Comment shush Dad, or say Marco. Follow for Part 7.",
    shots=[
        dict(scene="icehall", hook="Don't say Marco. Dad's carrying you, but something behind you just did.", card="DAD'S CARRYING ME. WHO SAID MARCO?",
             card_y=300, cam=[1.38, 1.46, 0.53, 0.47], p=dict(_IH6, mouth=0.6)),
        dict(scene="icepool", text="I grabbed the wet hand.", cam=[1.25, 1.35, 0.6, 0.66], sfx=["cloth"], p=dict(_IP6, hand=1, tug=1)),
        dict(scene="icepool", text="The cold one let go... and sank.", cam=[1.3, 1.4, 0.4, 0.6], sfx=["bubbles"], p=dict(_IP6, hand=[1.0, 0.0])),
        dict(scene="icehall", text="The real Dad carried me inside.", cam=[1.05, 1.15, 0.5, 0.55], sfx=["cloth"], p=dict(warm=1, walk=1)),
        dict(scene="icehall", text="The hall lights clicked off.", cam=[1.1, 1.2, 0.5, 0.5], sfx=["click", "icedrop"], p=dict(lights=[1.0, 0.0], drop=[0.0, 1.0], walk=0.6)),
        dict(scene="icehall", text="Then... grey fingers curled around the ice machine.", cam=[1.15, 1.3, 0.55, 0.42], flash=True, fx=["shake"], sfx=["sting"],
             p=dict(view="close", fingers=[0.0, 1.0], long=[0.0, 0.5])),
        dict(scene="icehall", text="It whispered Marco... in my voice.", cam=[1.1, 1.2, 0.6, 0.38], p=dict(view="close", fingers=1, long=0.5, peek=[0.0, 1.0], mouth=1)),
        dict(scene="icehall", say="Polo.", voice="dad", cam=[1.05, 1.15, 0.5, 0.5], p=dict(view="dad", dadturn=[0.0, 1.0], walk=0.3)),
        dict(scene="icehall", text="Shush Dad... or say Marco back?", cam=[1.38, 1.42, 0.53, 0.47], fx=["red"], p=dict(_IH6, mouth=0.4), hold=0.4),
    ])
STORIES.append(MARCO6)   # added 2026-12-30 15:29 (icehall scene + hotelhall amb + icedrop sfx; stills r1); render after Rock Paper posts (17:29+) for ~20:30

# ------------------------------------------------------------------ Coin Dumpling Part 1 (2026-12-30 16:29 run): fresh Part 1 for the ~23:30 slot.
# HOLD STANDOUT steer (Chair Count 17.1 s, Thumbs Up 14.3 s): trusted adult VISIBLE but BUSY (Grandma at the stove, back to me,
# stirring) + the copy's hands SEEN right beside mine (two long grey hands folding a dumpling with Grandma's seven pleats) + it does
# Grandma's ritual (presses the luck coin in). Seasonal (Dec 30: folding the New Year's dumplings). New location + new scene
# `dumplings` + amb `simmer`. First indoor-kitchen Part 1 since the hold shape was found; the busy adult is in frame in every wide shot.
# Vote EAT IT / CALL GRANDMA.
_DMP = dict(hands=1, fold=0.85, coin=0.6, long=0.4)
COINDUMPLING = dict(
    slug="108-coin-dumpling", part=1, style="noir", title="Coin Dumpling", series="COIN DUMPLING, PART 1", amb="simmer", amb_map=True, end=3.0,
    choice=(("EAT IT", "eat"), ("CALL GRANDMA", "call")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment eat it, or call Grandma. Follow for Part 2.",
    shots=[
        dict(scene="dumplings", hook="Don't eat it. Grandma's cooking, but grey hands just folded it.", card="GRANDMA'S COOKING. WHO FOLDED THIS?",
             card_y=760, cam=[1.30, 1.38, 0.56, 0.64], p=dict(_DMP)),
        dict(scene="dumplings", text="Every December 30th, Grandma and I fold dumplings.", cam=[1.1, 1.22, 0.5, 0.55],
             sfx=["cloth"], p=dict(warm=1, lights=1, hands=0)),
        dict(scene="dumplings", text="One hides a coin, for luck.", cam=[1.2, 1.32, 0.45, 0.8], p=dict(warm=1, lights=1, hands=0)),
        dict(scene="dumplings", text="The light buzzed off.", cam=[1.05, 1.15, 0.5, 0.45], sfx=["click"], p=dict(lights=[1.0, 0.0], hands=0)),
        dict(scene="dumplings", text="Then... grey hands folded one beside mine.", cam=[1.35, 1.5, 0.6, 0.8], flash=True, fx=["shake"],
             sfx=["sting"], p=dict(hands=[0.0, 1.0], fold=[0.0, 0.3])),
        dict(scene="dumplings", text="Seven pleats, like Grandma's... then the coin.", cam=[1.05, 1.15, 0.5, 0.5],
             p=dict(view="close", hands=1, fold=[0.3, 1.0], coin=[0.0, 1.0], long=[0.2, 0.6])),
        dict(scene="dumplings", text="Grandma hasn't turned around.", cam=[1.15, 1.3, 0.5, 0.45], p=dict(view="gma")),
        dict(scene="dumplings", text="It put it on my plate.", cam=[1.15, 1.25, 0.5, 0.75], sfx=["cloth"],
             p=dict(hands=1, fold=1, coin=1, long=0.6, slide=[0.0, 1.0])),
        dict(scene="dumplings", text="Eat it... or call Grandma?", cam=[1.30, 1.34, 0.56, 0.64], fx=["red"], p=dict(_DMP, fold=1, coin=1, long=0.8), hold=0.4),
    ])
STORIES.append(COINDUMPLING)   # added 2026-12-30 16:29 (dumplings scene + simmer amb + story; stills r2); render after Marco P6 posts (20:29+) for ~23:30

# ------------------------------------------------------------------ Clink Part 1 (2026-12-30 21:29 run): fresh Part 1 for the ~Dec 31 05:30 slot.
# HOLD STANDOUT steer (Chair Count 16.8 s, Thumbs Up 14.5 s, Marco P5 13.1 s): trusted adult VISIBLE but BUSY (Dad at the far end of
# the driveway by the mailbox, shoveling under the streetlight, in frame in every wide shot) + the copy's hands SEEN right beside me
# (a long-handled black shovel held by two long grey hands, sliding in next to my blue one) + it does OUR ritual (the luck clink in
# the middle). New location + new scene `shovel`, new sfx `clink` + `scrape` (CC0 Kenney impacts). Hook formula never-rule (85.8;
# breaks a 4-hook dont-away run). Vote CLINK BACK / RUN TO DAD.
_SVH = dict(grey=1, clink=0.62, long=0.5)
CLINK = dict(
    slug="109-clink", part=1, style="noir", title="Clink", series="CLINK, PART 1", amb="snowpath", amb_map=True, end=3.0,
    choice=(("CLINK BACK", "clink"), ("RUN TO DAD", "run")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment clink back, or run to Dad. Follow for Part 2.",
    shots=[
        dict(scene="shovel", hook="Never clink a shovel back when Dad's still at the mailbox.", card="DAD'S AT THE MAILBOX. WHO CLINKED?",
             card_y=900, cam=[1.32, 1.42, 0.64, 0.64], sfx=["clink"], p=dict(_SVH)),
        dict(scene="shovel", text="Snow nights, Dad and I shovel toward each other.", cam=[1.05, 1.15, 0.5, 0.5],
             sfx=["scrape"], p=dict(warm=1, lights=1)),
        dict(scene="shovel", text="In the middle, we clink for luck.", cam=[1.1, 1.2, 0.42, 0.42], p=dict(view="dad", warm=1, lights=1)),
        dict(scene="shovel", text="The garage light clicked off.", cam=[1.05, 1.12, 0.5, 0.55], sfx=["click"], p=dict(lights=[1.0, 0.0])),
        dict(scene="shovel", text="Then... something clinked mine.", cam=[1.35, 1.5, 0.55, 0.72], flash=True, fx=["shake"],
             sfx=["clink", "sting"], p=dict(grey=[0.0, 1.0], clink=[0.0, 0.62])),
        dict(scene="shovel", text="Long grey fingers, beside me.", cam=[1.05, 1.15, 0.5, 0.5], p=dict(view="close", grey=1, long=[0.2, 0.7])),
        dict(scene="shovel", text="Dad's at the mailbox.", cam=[1.1, 1.2, 0.5, 0.5], p=dict(view="dad")),
        dict(scene="shovel", text="Now it scrapes when I scrape.", cam=[1.15, 1.25, 0.55, 0.7], sfx=["scrape"], p=dict(grey=1, scrape=1, long=0.7)),
        dict(scene="shovel", text="Clink back... or run to Dad?", cam=[1.32, 1.38, 0.64, 0.64], fx=["red"], p=dict(_SVH, long=0.8), hold=0.4),
    ])
STORIES.append(CLINK)   # added 2026-12-30 21:29 (shovel scene + clink/scrape sfx + story); stills r1; render after Coin Dumpling posts (23:29+) for ~05:30 Dec 31

# ------------------------------------------------------------------ Sparkler Part 1 (2026-12-31 00:29 run): NYE Part 1 for Dec 31 evening US.
# HOLD STANDOUT steer (Chair Count 16.8 s, Thumbs Up 14.4 s, Marco P5 13.3 s): trusted adult VISIBLE but BUSY (Mom on the bottom back
# step, flicking a lighter that won't catch, in frame in every wide shot) + the copy's hand SEEN right beside me, doing OUR ritual
# (writing Mom's half of the year, "20", in the air with a sparkler, in her loopy handwriting). New location (back yard) + new scene
# `sparklers` + new sfx `sparkler` / `lighter` + new amb `nyeyard`. Hook dont-other 100.0 (alts 92.6 / 80.2 / 76.4 / 66.2).
# Vote WRITE / RUN (one word each, matches the caption).
_SPH = dict(grey=1, gw=1, long=0.5)
SPARKLER = dict(
    slug="110-sparkler", part=1, style="noir", title="Sparkler", series="SPARKLER, PART 1", amb="nyeyard", amb_map=True, end=3.0,
    choice=(("WRITE", "write"), ("RUN", "run")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment write, or run. Follow for Part 2.",
    shots=[
        dict(scene="sparklers", hook="Don't write your half. Mom can't light hers. Who wrote twenty?", card="MOM'S IS DARK. WHO WROTE 20?",
             card_y=250, cam=[1.32, 1.42, 0.58, 0.5], sfx=["sparkler"], p=dict(_SPH)),
        dict(scene="sparklers", text="Every New Year's, Mom writes twenty in sparks.", cam=[1.05, 1.15, 0.5, 0.5],
             sfx=["sparkler"], p=dict(view="mom", warm=1, porch=1, momlit=1, mw=[0.0, 1.0], mine=1, myw=[0.0, 0.45])),
        dict(scene="sparklers", text="I write twenty-seven.", cam=[1.12, 1.22, 0.62, 0.45], p=dict(warm=1, porch=1, momlit=1, mw=1, mine=1, myw=[0.45, 1.0])),
        dict(scene="sparklers", text="Her lighter wouldn't catch.", cam=[1.05, 1.12, 0.45, 0.55], sfx=["lighter"], p=dict(porch=0)),
        dict(scene="sparklers", text="Then... a sparkler hissed beside me.", cam=[1.3, 1.45, 0.6, 0.5], flash=True, fx=["shake"],
             sfx=["sparkler", "sting"], p=dict(grey=[0.0, 1.0], gw=[0.0, 0.12])),
        dict(scene="sparklers", text="A grey hand wrote it. In Mom's loops.", cam=[1.05, 1.12, 0.5, 0.5], sfx=["sparkler"],
             p=dict(view="close", grey=1, gw=[0.12, 1.0], long=[0.2, 0.7])),
        dict(scene="sparklers", text="Mom's clicking her lighter.", cam=[1.1, 1.2, 0.5, 0.5], sfx=["lighter"], p=dict(view="mom")),
        dict(scene="sparklers", text="Now it holds its flame to mine.", cam=[1.15, 1.28, 0.45, 0.62], p=dict(_SPH, offer=[0.0, 1.0], long=0.7)),
        dict(scene="sparklers", text="Write my half... or run to Mom?", cam=[1.32, 1.38, 0.58, 0.5], fx=["red"], p=dict(_SPH, long=0.8), hold=0.4),
    ])
STORIES.append(SPARKLER)   # added 2026-12-31 00:29 (sparklers scene + sparkler/lighter sfx + nyeyard amb + story); stills r1; render for Dec 31 evening US

# ------------------------------------------------------------------ Last Piece Part 1 (2026-12-31 03:29 run): fresh non-seasonal Part 1.
# HOLD STANDOUT steer (Chair Count 16.9 s, Thumbs Up 14.6 s, Marco P5 13.3 s): trusted adult VISIBLE but BUSY (Grandpa at the far
# window on the kitchen wall phone, back to me, in frame in every wide shot) + the copy's hand SEEN right beside me (a long grey hand
# from the empty chair on my right) + it does OUR ritual (handing me the last piece, which Grandpa keeps in his shirt pocket).
# New location (Grandpa's den, card table) + new scene `puzzle` + new sfx `table_tap` / `piece_snap` (CC0 Kenney wood). Hook
# dont-other 84.4 (alts 87.0 never-rule / 79.3 / 77.8 / 42.0 / 30.0; chose the contradiction over the rule). Vote TAKE IT / TELL GRANDPA.
_PZH = dict(grey=1, long=0.5)
LASTPIECE = dict(
    slug="111-last-piece", part=1, style="noir", title="Last Piece", series="LAST PIECE, PART 1", amb="house", amb_map=True, end=3.0,
    choice=(("TAKE IT", "take"), ("TELL GRANDPA", "tell")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment take it, or tell Grandpa. Follow for Part 2.",
    shots=[
        dict(scene="puzzle", hook="Don't take the last piece. Grandpa still has it in his pocket.", card="GRANDPA HAS IT. WHO'S HOLDING THIS?",
             card_y=760, cam=[1.32, 1.42, 0.6, 0.6], p=dict(_PZH)),
        dict(scene="puzzle", text="Every winter, Grandpa and I do one puzzle.", cam=[1.05, 1.15, 0.5, 0.6], p=dict(warm=1, lights=1)),
        dict(scene="puzzle", text="He always pockets the last piece.", cam=[1.05, 1.12, 0.5, 0.5], p=dict(view="gpa", warm=1, lights=1)),
        dict(scene="puzzle", text="The light clicked off.", cam=[1.05, 1.12, 0.5, 0.55], sfx=["click"], p=dict(lights=[1.0, 0.0])),
        dict(scene="puzzle", text="Then... two taps, beside me.", cam=[1.35, 1.5, 0.62, 0.8], flash=True, fx=["shake"],
             sfx=["table_tap", "sting"], p=dict(grey=[0.0, 1.0], tap=1)),
        dict(scene="puzzle", text="A grey hand, holding the last piece.", cam=[1.05, 1.12, 0.5, 0.5], p=dict(view="close", grey=1, long=[0.2, 0.7])),
        dict(scene="puzzle", text="Grandpa's on the phone.", cam=[1.1, 1.2, 0.5, 0.5], p=dict(view="gpa")),
        dict(scene="puzzle", text="Now it's over the hole.", cam=[1.15, 1.25, 0.55, 0.7], p=dict(_PZH, offer=[0.0, 1.0], long=0.7)),
        dict(scene="puzzle", text="Take it... or tell Grandpa?", cam=[1.32, 1.38, 0.6, 0.62], fx=["red"], p=dict(_PZH, long=0.8), hold=0.4),
    ])
STORIES.append(LASTPIECE)   # added 2026-12-31 03:29 (puzzle scene + table_tap/piece_snap sfx + story); stills r1; render when backlog has room

# ------------------------------------------------------------------ Grapes Part 1 (2026-12-31 06:29 run): NYE / New Year's Day Part 1.
# Trend premise kept since 12-27 (trends.md): "12 grapes at midnight, one per chime". HOLD STANDOUT steer (Chair Count 16.8 s, Thumbs
# Up 14.4 s, Marco P5 12.7 s): trusted adult VISIBLE but BUSY (Dad at the TV, back to me, counting the chimes with a raised finger, in
# every wide shot) + the copy's hand SEEN right beside me (long grey hand from the empty chair) + it joins OUR ritual (adds a 13th,
# peeled grape to the ring of twelve Dad laid out). New location (dining room) + new scene `grapes` + new sfx `midnight_chime` /
# `grape_drop`. Hook dont-other 94.8 "Don't eat the thirteenth grape. Dad only gave me twelve." (alts 85.8 never-rule / 84.4 / 80.8
# only-X / 53.4). Vote EAT IT / DROP IT (fresh words: Coin Dumpling used CALL GRANDMA, Clink RUN TO DAD).
_GRH = dict(grey=1, long=0.5)
GRAPES = dict(
    slug="112-grapes", part=1, style="noir", title="Grapes", series="GRAPES, PART 1", amb="house", amb_map=True, end=3.0,
    choice=(("EAT IT", "eat"), ("DROP IT", "drop")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment eat it, or drop it. Follow for Part 2.",
    shots=[
        dict(scene="grapes", hook="Don't eat the thirteenth grape. Dad only gave me twelve.", card="DAD GAVE 12. WHO GAVE 13?",
             card_y=1060, cam=[1.32, 1.42, 0.45, 0.5], sfx=["midnight_chime"], p=dict(_GRH)),
        dict(scene="grapes", text="Every New Year's, Dad lays out twelve grapes.", cam=[1.05, 1.15, 0.45, 0.7], p=dict(warm=1, lights=1)),
        dict(scene="grapes", text="One per chime, with the TV.", cam=[1.05, 1.12, 0.5, 0.5], sfx=["midnight_chime"],
             p=dict(view="dad", warm=1, lights=1)),
        dict(scene="grapes", text="The light went out.", cam=[1.05, 1.12, 0.5, 0.55], sfx=["click"], p=dict(lights=[1.0, 0.0])),
        dict(scene="grapes", text="Then... a thirteenth grape dropped in.", cam=[1.35, 1.5, 0.45, 0.78], flash=True, fx=["shake"],
             sfx=["grape_drop", "sting"], p=dict(grey=[0.0, 1.0], dropt=1)),
        dict(scene="grapes", text="From the empty chair beside me.", cam=[1.05, 1.12, 0.5, 0.5], p=dict(view="close", grey=1, drop=1, long=[0.2, 0.7])),
        dict(scene="grapes", text="Dad keeps counting.", cam=[1.1, 1.2, 0.5, 0.5], sfx=["midnight_chime"], p=dict(view="dad")),
        dict(scene="grapes", text="Now it holds it to my lips.", cam=[1.15, 1.25, 0.55, 0.75], p=dict(_GRH, drop=1, offer=[0.0, 1.0], long=0.7)),
        dict(scene="grapes", text="Eat it... or drop it?", cam=[1.32, 1.38, 0.45, 0.5], fx=["red"], p=dict(_GRH, long=0.8), hold=0.4),
    ])
STORIES.append(GRAPES)   # added 2026-12-31 06:29 (grapes scene + midnight_chime/grape_drop sfx + story); stills r1; render for Jan 1

# ------------------------------------------------------------------ Selfies Part 1 (2026-12-31 09:29 run): NYE photo-dump Part 1.
# Trend premise (trends.md 12-28 + 12-31): year-end "photo dump" / last-photo-of-the-year posts, Dec 31. Winning shape: private family
# ritual (Mom and I take the SAME selfie on the couch on the 1st of every month) that something else has been in all year; Mom
# asleep beside me (dont-asleep-but hook formula, top hold); the impossibility visible in frame 1 (the 12-photo grid with the grey
# figure's flash eyeshine in every thumbnail). New scene `selfies` (phone camera roll, eased swipes, eyeshine, 13th photo by itself,
# real grey fingers on my thumb). Hook 92.6 "Don't post our selfies. Mom's asleep, but it's in all twelve." (alts 84.4 only /
# 81.8 dont-other / 80.2 never). Vote POST IT / DELETE IT.
SELFIES = dict(
    slug="113-selfies", part=1, style="noir", title="Selfies", series="SELFIES, PART 1", amb="house", amb_map=True, end=3.0,
    choice=(("POST IT", "post"), ("DELETE IT", "delete")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment post it, or delete it. Follow for Part 2.",
    shots=[
        dict(scene="selfies", hook="Don't post our selfies. Mom's asleep, but it's in all twelve.", card="IT'S IN ALL 12 SELFIES", card_y=250,
             cam=[1.32, 1.42, 0.5, 0.42], p=dict(view="grid", hdr=0)),
        dict(scene="selfies", text="Every month, the same selfie with Mom.", cam=[1.05, 1.15, 0.5, 0.55], p=dict(m=0.0)),
        dict(scene="selfies", text="Tonight's photo dump.", cam=[1.1, 1.2, 0.5, 0.4], p=dict(view="grid")),
        dict(scene="selfies", text="January... something's at the window.", cam=[1.3, 1.6, 0.36, 0.3], p=dict(m=0.0)),
        dict(scene="selfies", text="June... the doorway.", cam=[1.2, 1.35, 0.6, 0.35], sfx=["whoosh"], p=dict(m=[0.0, 5.0])),
        dict(scene="selfies", text="December... its hand is on Mom's shoulder.", cam=[1.35, 1.5, 0.45, 0.45], flash=True, fx=["shake"],
             sfx=["sting"], p=dict(m=[10.4, 11.0])),
        dict(scene="selfies", text="Mom's asleep beside me.", cam=[1.05, 1.12, 0.4, 0.6], p=dict(view="room")),
        dict(scene="selfies", text="Then my phone took a thirteenth.", cam=[1.15, 1.3, 0.5, 0.45], sfx=["shutter"], fx=["shake"],
             p=dict(m=11.0, new=[0.0, 1.0], shutter=1)),
        dict(scene="selfies", text="Its cheek touches mine.", cam=[1.3, 1.45, 0.62, 0.48], p=dict(m=11.0, new=1.0)),
        dict(scene="selfies", text="Post it... or delete it?", cam=[1.32, 1.38, 0.55, 0.55], fx=["red"], p=dict(m=11.0, new=1.0, touch=[0.0, 1.0]), hold=0.4),
    ])
STORIES.append(SELFIES)   # added 2026-12-31 09:29 (selfies scene + story); stills r1; render when the backlog has room (Grapes posts 11:29)

# ------------------------------------------------------------------ Suitcase Part 1 (2026-12-31 12:29 run): NYE suitcase-lap Part 1.
# Seasonal premise (trends.md 12-27, upworthy NYE traditions): the empty-suitcase lap round the block at midnight for a year of
# travel. Winning shape: private family ritual (Dad and I roll EMPTY suitcases round the block every NYE) + trusted adult visible but
# far/busy (Dad waiting at the corner, waving me on; dont-away formula) + the impossibility in frame 1 (grey fingers out of the
# zipper gap of my empty red suitcase). New scene `suitcase` + amb `suitcaselap`. Hook 84.4 "Don't run the lap. Dad's ahead, but my
# empty suitcase is knocking." (alts 84.4 dont-other / 79.4 only / 49.8). Vote LET GO / KEEP RUNNING.
SUITCASE = dict(
    slug="114-suitcase", part=1, style="noir", title="Suitcase", series="SUITCASE, PART 1", amb="suitcaselap", amb_map=True, end=3.0,
    choice=(("LET GO", "letgo"), ("KEEP RUNNING", "keeprunning")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment let go, or keep running. Follow for Part 2.",
    shots=[
        dict(scene="suitcase", hook="Don't run the lap. Dad's ahead, but my empty suitcase is knocking.", card="MY EMPTY SUITCASE KNOCKED", card_y=250,
             cam=[1.4, 1.5, 0.5, 0.6], p=dict(run=0.0, zip=0.7, grey=0.8, knock=1)),
        dict(scene="suitcase", text="Every New Year's Eve, Dad and I roll empty suitcases round the block.", amb="suitcaselap", cam=[1.05, 1.15, 0.5, 0.5],
             p=dict(warm=1.0, run=0.8)),
        dict(scene="suitcase", text="Tonight Dad ran ahead.", amb="suitcaselap", cam=[1.25, 1.5, 0.52, 0.42], p=dict(run=0.8, view="dad")),
        dict(scene="suitcase", text="Halfway... mine got heavy.", amb="suitcaselap", cam=[1.1, 1.25, 0.5, 0.7], p=dict(run=[0.8, 0.1], heavy=[0.0, 1.0])),
        dict(scene="suitcase", text="It knocked. From inside.", cam=[1.6, 1.75, 0.5, 0.7], sfx=["knock"], fx=["shake"],
             p=dict(run=0.0, heavy=1.0, knock=1)),
        dict(scene="suitcase", text="The zipper opened... by itself.", cam=[1.35, 1.5, 0.5, 0.5], flash=True, sfx=["zip", "sting"],
             p=dict(run=0.0, heavy=1.0, zip=[0.0, 0.8], view="close")),
        dict(scene="suitcase", text="A grey hand slid onto mine.", cam=[1.15, 1.3, 0.5, 0.7], fx=["shake"],
             p=dict(run=0.0, heavy=1.0, zip=0.8, grey=1.0, reach=[0.0, 1.0])),
        dict(scene="suitcase", text="Dad's waving me on.", cam=[1.25, 1.4, 0.52, 0.42], p=dict(run=0.0, view="dad", zip=0.8, grey=1.0, reach=1.0)),
        dict(scene="suitcase", text="Let go... or keep running?", cam=[1.32, 1.4, 0.5, 0.62], fx=["red"],
             p=dict(run=0.0, heavy=1.0, zip=0.8, grey=1.0, reach=1.0, long=[0.0, 1.0], knock=1), hold=0.4),
    ])
STORIES.append(SUITCASE)   # added 2026-12-31 12:29 (suitcase scene + suitcaselap amb + story); stills r1; render after Selfies posts (14:29)

# ------------------------------------------------------------------ Pot Bang Part 1 (2026-12-31 15:29 run): NYE pots-and-pans Part 1.
# Seasonal premise: banging pots and pans at midnight to scare off last year's bad luck (a real NYE tradition people do tonight; our
# own signal = Grapes drew 16 shares for a real tradition). Winning shape: private family ritual + secret signal (Grandpa and I bang
# pots on his porch at midnight; our beat = three fast, one slow) + trusted adult visible but ASLEEP (recliner, through the lit window;
# away/asleep holds better) + the impossibility in frame 1 (a long grey hand banging Grandpa's dented stockpot beside me). New scene
# `porchpots` + sfx potbang / potbang_big on the picture's beat clock. Hook 85.8 dont-away (alts 84.4 / 80.0 only / 34.2).
POTBANG = dict(
    slug="115-pot-bang", part=1, style="noir", title="Pot Bang", series="POT BANG, PART 1", amb="nyeyard", amb_map=True, end=3.0,
    choice=(("BANG BACK", "bangback"), ("GO INSIDE", "goinside")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment bang back, or go inside. Follow for Part 2.",
    shots=[
        dict(scene="porchpots", hook="Don't bang back. Grandpa's asleep, but his pot is banging.", card="GRANDPA'S POT IS BANGING", card_y=250,
             cam=[1.3, 1.4, 0.52, 0.6], sfx=["potbang_big"], p=dict(grey=1.0, gbang=1.0)),
        dict(scene="porchpots", text="Every New Year's, Grandpa and I bang pots.", cam=[1.05, 1.15, 0.5, 0.6], sfx=["potbang"],
             p=dict(warm=1.0, gp="away", bang=1.0)),
        dict(scene="porchpots", text="Three fast, one slow. Our beat.", cam=[1.0, 1.1, 0.5, 0.5], sfx=["potbang"], p=dict(view="pan", bang=1.0)),
        dict(scene="porchpots", text="Tonight he fell asleep in his chair.", cam=[1.0, 1.12, 0.5, 0.5], p=dict(view="window")),
        dict(scene="porchpots", text="At midnight, I banged alone.", cam=[1.1, 1.2, 0.5, 0.6], sfx=["potbang"], p=dict(bang=1.0)),
        dict(scene="porchpots", text="Then beside me... three fast, one slow.", cam=[1.0, 1.15, 0.5, 0.5], flash=True, sfx=["potbang_big", "sting"],
             p=dict(view="pot", grey=[0.0, 1.0], gbang=1.0)),
        dict(scene="porchpots", text="Grandpa's pot. A long grey hand.", cam=[1.4, 1.55, 0.4, 0.45], fx=["shake"], sfx=["potbang_big"],
             p=dict(view="pot", grey=1.0, gbang=1.0, long=[0.0, 0.6])),
        dict(scene="porchpots", text="He hasn't moved.", cam=[1.1, 1.2, 0.5, 0.5], p=dict(view="window", grey=1.0)),
        dict(scene="porchpots", text="Bang back... or go inside?", cam=[1.3, 1.4, 0.52, 0.6], fx=["red"], sfx=["potbang_big"],
             p=dict(grey=1.0, gbang=1.0, long=[0.6, 1.0]), hold=0.4),
    ])
STORIES.append(POTBANG)   # added 2026-12-31 15:29 (porchpots scene + potbang sfx + story); stills r1; render after Suitcase posts (17:29)

# ------------------------------------------------------------------ Bucket Part 1 (2026-12-31 18:29 run): NYE bucket-of-water Part 1.
# Seasonal premise: throwing a bucket of water out the window at midnight to throw out last year's bad luck (Cuban / Puerto Rican NYE
# custom; trends.md 12-31 16:40; real traditions get shared: Grapes 16 shares). Winning shape: private family ritual (Abuela and I
# throw it together from her second-floor window) + trusted adult visible but ASLEEP (her armchair) + the impossibility in frame 1
# (the pail back on the sill, full, a long grey arm up over the outer sill edge, a grey crown with eyeshine peeking). New scene
# `bucketsill` + sfx bucket_throw (pour, NO splash) / bucket_set. Hook 84.4 dont-away (alts 78.8 / 75.1 only / 42.0 statement).
BUCKET = dict(
    slug="116-bucket", part=1, style="noir", title="Bucket", series="BUCKET, PART 1", amb="nyeyard", amb_map=True, end=3.0,
    choice=(("THROW IT", "throwit"), ("WAKE ABUELA", "wakeabuela")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment throw it, or wake Abuela. Follow for Part 2.",
    shots=[
        dict(scene="bucketsill", hook="Don't throw the water. Abuela's asleep, but it came back full.", card="THE BUCKET CAME BACK FULL", card_y=250,
             cam=[1.35, 1.45, 0.48, 0.57], sfx=["bucket_set"], p=dict(grey=1.0)),
        dict(scene="bucketsill", text="Every New Year's, we throw water out her window.", cam=[1.05, 1.15, 0.5, 0.58],
             p=dict(warm=1.0)),
        dict(scene="bucketsill", text="Out goes the bad luck.", cam=[1.0, 1.1, 0.5, 0.5], sfx=["bucket_throw"], p=dict(warm=1.0, throw=[0.0, 1.0])),
        dict(scene="bucketsill", text="Tonight she fell asleep.", cam=[1.0, 1.12, 0.5, 0.55], p=dict(view="room")),
        dict(scene="bucketsill", text="At midnight, I threw it alone.", cam=[1.1, 1.2, 0.5, 0.55], sfx=["bucket_throw"], p=dict(throw=[0.0, 1.0])),
        dict(scene="bucketsill", text="No splash.", cam=[1.25, 1.4, 0.55, 0.45], p=dict(throw=1.0)),
        dict(scene="bucketsill", text="It came back up... full.", cam=[1.0, 1.15, 0.5, 0.58], flash=True, sfx=["sting"],
             p=dict(grey=[0.0, 1.0])),
        dict(scene="bucketsill", text="Long grey fingers on the rim.", cam=[1.3, 1.45, 0.5, 0.5], fx=["shake"], sfx=["bucket_set"],
             p=dict(view="bucket", grey=1.0, long=[0.0, 0.6])),
        dict(scene="bucketsill", text="She hasn't moved.", cam=[1.1, 1.2, 0.5, 0.5], p=dict(view="room", grey=1.0)),
        dict(scene="bucketsill", text="Throw it again... or wake Abuela?", cam=[1.35, 1.45, 0.48, 0.57], fx=["red"],
             p=dict(grey=1.0, long=[0.6, 1.0]), hold=0.4),
    ])
STORIES.append(BUCKET)   # added 2026-12-31 18:29 (bucketsill scene + bucket sfx + story); stills r1

# ------------------------------------------------------------------ First Sunrise Part 1 (2026-12-31 21:29 run): Jan 1 first-sunrise hike.
# Seasonal premise: climbing a hill for the first sunrise of the year (New Year's Day tradition, posts Jan 1 morning US time). Top-3
# shape (Chair Count / Thumbs Up / Marco P5): the grey thing DOES the trusted person's ritual right beside you (Grandpa's point +
# "there she is") while he is visibly elsewhere (still climbing the lower trail, headlamp on). Twist: it is not pointing at the sun,
# it is pointing at Grandpa. New scene `sunrise` = our first DAWN look (warm backlight, after a week of night scenes). Hook 93.8
# only-knows (alts 92.6 dont-other / 84.4 / 54.4); hookvariety OK (breaks a dont-asleep-but run).
FIRSTSUN = dict(
    slug="117-first-sunrise", part=1, style="noir", title="First Sunrise", series="FIRST SUNRISE, PART 1", amb="snowpath", amb_map=True, end=3.0,
    choice=(("STAY STILL", "staystill"), ("RUN TO GRANDPA", "runtograndpa")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment stay still, or run to Grandpa. Follow for Part 2.",
    shots=[
        dict(scene="sunrise", hook="Only your grandpa points at the 7:12 sunrise. He's still climbing.", card="GRANDPA'S STILL CLIMBING", card_y=250,
             cam=[1.3, 1.4, 0.5, 0.56], sfx=["whoosh"], p=dict(sun=1.0, grey=1.0, aim=0.0)),
        dict(scene="sunrise", text="Every New Year's, we climb Cooper Hill.", cam=[1.0, 1.1, 0.5, 0.6],
             sfx=["steps_snow"], p=dict(sun=[0.1, 0.25])),
        dict(scene="sunrise", text="He points... there she is.", cam=[1.0, 1.08, 0.5, 0.5],
             p=dict(view="gramps", sun=0.3, gwave=[0.0, 1.0])),
        dict(scene="sunrise", text="I got up first.", cam=[1.05, 1.15, 0.45, 0.62], sfx=["steps_snow"], p=dict(sun=[0.35, 0.6])),
        dict(scene="sunrise", text="At 7:12... a grey finger slid past me.", cam=[1.15, 1.3, 0.5, 0.55], flash=True, sfx=["sting"],
             p=dict(sun=[0.7, 1.0], grey=[0.0, 1.0], aim=0.0)),
        dict(scene="sunrise", text="There she is... in Grandpa's voice.", cam=[1.0, 1.1, 0.5, 0.5], fx=["shake"],
             p=dict(view="hand", sun=1.0, grey=1.0, aim=0.0)),
        dict(scene="sunrise", text="Not at the sun...", cam=[1.2, 1.3, 0.46, 0.58], sfx=["cloth"],
             p=dict(sun=1.0, grey=1.0, aim=[0.0, 1.0])),
        dict(scene="sunrise", text="It's pointing at Grandpa.", cam=[1.0, 1.12, 0.5, 0.5], fx=["shake"],
             p=dict(view="hand", sun=1.0, grey=1.0, aim=1.0, long=[0.0, 0.7])),
        dict(scene="sunrise", text="Stay still... or run to Grandpa?", cam=[1.3, 1.4, 0.5, 0.56], fx=["red"],
             p=dict(sun=1.0, grey=1.0, aim=1.0, long=0.7, gwave=1.0), hold=0.4),
    ])
STORIES.append(FIRSTSUN)   # added 2026-12-31 21:29 (sunrise scene + story); stills r1; render once a backlog slot frees (after Bucket posts 23:29)

# ------------------------------------------------------------------ Popcorn Part 1 (2027-01-01 02:29 run): New Year's Day first movie.
# Fresh Part 1 in the top-3 shape (grey thing DOES the trusted person's ritual beside you while he is visibly elsewhere): Dad's two
# popcorn shakes + "your turn", done by a grey hand over my shoulder from BEHIND the back row while Dad stands in the lit lobby doorway
# by the screen, both hands full. Twist: the back row has nothing behind it but the wall. New location (movie theater) + new scene
# `cinema` (one source = the screen; projector beam + dust over our head) + new sfx `popcorn_shake2` + new ambience `cinema`.
# Hook 88.0 dont-other (alts 85.6 only-knows / 50.8 question); hookvariety OK.
POPCORN = dict(
    slug="118-popcorn", part=1, style="noir", title="Popcorn", series="POPCORN, PART 1", amb="cinema", amb_map=True, end=3.0,
    choice=(("TAKE A HANDFUL", "takeahandful"), ("TURN AROUND", "turnaround")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment take a handful, or turn around. Follow for Part 2.", pov_ok=("your turn",),
    shots=[
        dict(scene="cinema", hook="Don't take a handful. Dad's by the door, but your popcorn shook twice.", card="DAD'S STILL BY THE DOOR", card_y=250,
             cam=[1.3, 1.4, 0.5, 0.52], sfx=["whoosh"], p=dict(grey=1.0, dad=1.0)),
        dict(scene="cinema", text="New Year's movie. Dad shakes the popcorn twice... your turn.", cam=[1.05, 1.2, 0.6, 0.66], sfx=["popcorn_shake2"],
             p=dict(dadoffer=1.0, shk=1, scr=[0.7, 1.0])),
        dict(scene="cinema", text="Back row. Dad's by the door, hands full.", cam=[1.0, 1.1, 0.5, 0.5], p=dict(view="door", dad=1.0)),
        dict(scene="cinema", text="Then... shake, shake. Behind my ear.", cam=[1.15, 1.3, 0.55, 0.6], flash=True, sfx=["sting", "popcorn_shake2"],
             p=dict(grey=1.0, shk=1, dad=1.0)),
        dict(scene="cinema", text="Your turn... in Dad's voice.", cam=[1.0, 1.1, 0.5, 0.5], fx=["shake"], p=dict(view="hand", grey=1.0)),
        dict(scene="cinema", text="Nothing behind me. Just the wall.", cam=[1.05, 1.2, 0.55, 0.5], sfx=["cloth"],
             p=dict(view="back", eyes=[0.0, 1.0])),
        dict(scene="cinema", text="Take a handful... or turn around?", cam=[1.3, 1.4, 0.5, 0.52], fx=["red"],
             p=dict(grey=1.0, dad=1.0), hold=0.4),
    ])
STORIES.append(POPCORN)   # added 2027-01-01 02:29 (cinema scene + popcorn_shake2 sfx + cinema amb + story); stills r1

# ------------------------------------------------------------------ Haircut Part 1 (2027-01-01 05:29 run)
# Fresh Part 1 in the top-3 shape (grey thing DOES the trusted person's ritual beside you while he is visibly elsewhere): Dad's
# First Sunday kitchen haircut always ends with two snips behind my ear, two puffs on my neck and "all done, champ". Dad went out
# to the garage for the clipper charger; I can see him through the kitchen window. Then two snips + two cold puffs + "all done,
# champ" behind me. Twist: Dad turns in the garage and holds up OUR scissors. New location (kitchen haircut at night) + new
# scene `haircut` (pendant lamp = one source) + new sfx `snip2`. Hook 85.6 dont-asleep-style (alts 78.6 only-knows / 36.4 question).
HAIRCUT = dict(
    slug="119-haircut", part=1, style="noir", title="Haircut", series="HAIRCUT, PART 1", amb="house", amb_map=True, end=3.0,
    choice=(("SIT STILL", "sitstill"), ("CALL DAD", "calldad")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment sit still, or call Dad. Follow for Part 2.", pov_ok=("all done, champ",),
    shots=[
        dict(scene="haircut", hook="Don't move. Dad's in the garage, but someone's cutting your hair.", card="DAD'S IN THE GARAGE", card_y=250,
             cam=[1.3, 1.4, 0.5, 0.5], sfx=["whoosh"], p=dict(grey=1.0, dad=1.0, snip=1)),
        dict(scene="haircut", text="Dad's Sunday haircut. Two snips, two puffs... all done, champ.", cam=[1.05, 1.2, 0.45, 0.6],
             sfx=["snip2"], p=dict(dadhand=[0.0, 1.0], dad=0.0)),
        dict(scene="haircut", text="He went to the garage for the charger.", cam=[1.0, 1.1, 0.5, 0.5], p=dict(view="garage", dad=1.0)),
        dict(scene="haircut", text="Then... snip, snip. Behind my ear.", cam=[1.15, 1.3, 0.58, 0.55], flash=True, sfx=["sting", "snip2"],
             p=dict(grey=[0.0, 1.0], snip=1, dad=1.0)),
        dict(scene="haircut", text="Two cold puffs. All done, champ... in Dad's voice.", cam=[1.0, 1.1, 0.5, 0.5], fx=["shake"],
             sfx=["breath_back"], p=dict(view="hand", grey=1.0, puff=1.0, snip=1)),
        dict(scene="haircut", text="Dad's holding up our scissors. In the garage.", cam=[1.0, 1.1, 0.5, 0.5], sfx=["cloth"],
             p=dict(view="garage", dad=1.0, dsc=[0.0, 1.0])),
        dict(scene="haircut", text="Sit still... or call Dad?", cam=[1.3, 1.4, 0.5, 0.5], fx=["red"],
             p=dict(grey=1.0, dad=1.0, dsc=1.0), hold=0.4),
    ])
STORIES.append(HAIRCUT)   # added 2027-01-01 05:29 (haircut scene + snip2 sfx + story); stills r1

# ------------------------------------------------------------------ Claw Part 1 (2027-01-01 08:29 run)
# Fresh Part 1 in the top-3 shape (grey thing DOES the trusted person's ritual beside you while she is visibly elsewhere): every
# Friday at Galaxy Pizza, Mom puts her hand over mine on the claw machine's stick and counts "three, two, drop". Tonight she is at
# the far prize counter counting our tickets (visible in frame 1). A cold grey hand closes over mine and counts it in Mom's voice;
# the claw drops by itself. Twist: it comes up holding a grey doll wearing MY red jacket. New location (arcade claw machine) + new
# scene `arcade` (one source = the cabinet light) + new sfx `claw_drop` + new ambience `arcade`. Hook 83.0 dont-other
# (alts 84.4 "Don't press drop..." = less visible in frame 1, 62.6 only-knows, 39.2 question).
CLAW = dict(
    slug="120-claw", part=1, style="noir", title="Claw", series="CLAW, PART 1", amb="arcade", amb_map=True, end=3.0,
    choice=(("TAKE THE DOLL", "takethedoll"), ("RUN TO MOM", "runtomom")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment take the doll, or run to Mom. Follow for Part 2.", pov_ok=("three, two, drop",),
    shots=[
        dict(scene="arcade", hook="Don't let go. Mom's at the counter, but her hand is on yours.", card="MOM'S AT THE COUNTER", card_y=820,
             cam=[1.3, 1.4, 0.44, 0.62], sfx=["whoosh"], p=dict(grey=1.0, mom=1.0)),
        dict(scene="arcade", text="Fridays, Mom's hand on mine... three, two, drop.", cam=[1.05, 1.2, 0.55, 0.62],
             sfx=["claw_drop"], p=dict(momhand=[0.0, 1.0], mom=0.0, clawy=[0.0, 0.6])),
        dict(scene="arcade", text="Tonight she's at the counter, counting tickets.", cam=[1.0, 1.1, 0.5, 0.5], p=dict(view="counter", mom=1.0)),
        dict(scene="arcade", text="Then... a cold hand closed over mine.", cam=[1.15, 1.3, 0.55, 0.72], flash=True, sfx=["sting"],
             p=dict(grey=[0.0, 1.0], mom=1.0)),
        dict(scene="arcade", text="Three, two, drop... in Mom's voice.", cam=[1.0, 1.1, 0.5, 0.5], fx=["shake"], sfx=["claw_drop"],
             p=dict(grey=1.0, mom=1.0, clawy=[0.0, 1.0], grab=[0.0, 1.0])),
        dict(scene="arcade", text="Up came a grey doll... in my red jacket.", cam=[1.0, 1.1, 0.5, 0.5], sfx=["cloth"],
             p=dict(view="claw", doll=1.0, grab=1.0, clawy=[0.9, 0.3])),
        dict(scene="arcade", text="Take the doll... or run to Mom?", cam=[1.3, 1.4, 0.44, 0.62], fx=["red"],
             p=dict(grey=1.0, mom=1.0, doll=1.0, grab=1.0, clawy=0.3), hold=0.4),
    ])
STORIES.append(CLAW)   # added 2027-01-01 08:29 (arcade scene + claw_drop sfx + arcade amb + story); stills r1

# ------------------------------------------------------------------ Dishes Part 1 (2027-01-01 11:29 run)
# Fresh Part 1 in the top-3 shape (grey thing DOES the trusted person's ritual beside you while she is visibly elsewhere): after
# dinner at Grandma Nell's she washes and I dry, and she hands me every plate with two taps of her ring on the rim and "here you
# go, sweet pea". Tonight the cat got out and she is in the snowy back yard with a flashlight (visible through the window over the
# sink in frame 1). A wet grey hand rises out of the suds, taps the plate twice and says it in her voice. Twist: in the black
# window's reflection there is only me at the sink. New location (kitchen sink at night) + new scene `dishes` (one source = the
# bare bulb over the sink) + new sfx `plate_tap2` + new ambience `sink`. Hook 85.6 dont-other (alts 86.8 = vaguer "it just tapped
# twice", 62.6 only-knows, 43.4 question).
DISHES = dict(
    slug="121-dishes", part=1, style="noir", title="Dishes", series="DISHES, PART 1", amb="sink", amb_map=True, end=3.0,
    choice=(("DRY IT", "dryit"), ("RUN OUTSIDE", "runoutside")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment dry it, or run outside. Follow for Part 2.", pov_ok=("here you go, sweet pea",),
    shots=[
        dict(scene="dishes", hook="Don't take the plate. Grandma's outside, but someone's handing you dishes.", card="GRANDMA'S IN THE YARD", card_y=1430,
             cam=[1.3, 1.4, 0.5, 0.5], sfx=["whoosh"], p=dict(grey=1.0, gma=1.0)),
        dict(scene="dishes", text="Grandma washes, I dry. Tap, tap... here you go, sweet pea.", cam=[1.05, 1.2, 0.5, 0.6],
             sfx=["plate_tap2"], p=dict(gmahand=[0.0, 1.0], gma=0.0)),
        dict(scene="dishes", text="Tonight she's in the yard, calling the cat.", cam=[1.0, 1.1, 0.5, 0.5], keep=(260, 760, 760, 1320), p=dict(view="yard", gma=1.0)),   # r2: keep Grandma + beam in every auto-cut sub-shot
        dict(scene="dishes", text="Then... tap, tap. Beside me.", cam=[1.15, 1.3, 0.55, 0.6], flash=True, sfx=["sting", "plate_tap2"],
             p=dict(grey=[0.0, 1.0], tap=1, gma=1.0)),
        dict(scene="dishes", text="Here you go, sweet pea... in Grandma's voice.", cam=[1.0, 1.1, 0.5, 0.5], fx=["shake"],
             sfx=["plate_tap2"], p=dict(view="hand", grey=1.0, tap=1)),
        dict(scene="dishes", text="In the window... it's just me at the sink.", cam=[1.0, 1.1, 0.5, 0.5], sfx=["cloth"],
             p=dict(view="reflect", grey=1.0, gma=1.0, refl=[0.0, 1.0])),
        dict(scene="dishes", text="Dry it... or run outside?", cam=[1.3, 1.4, 0.5, 0.5], fx=["red"],
             p=dict(grey=1.0, gma=1.0), hold=0.4),
    ])
STORIES.append(DISHES)   # added 2027-01-01 11:29 (dishes scene + plate_tap2 sfx + sink amb + story); stills r1

# Fresh Part 1 in the top-3 shape (grey thing DOES the trusted person's ritual beside you while he is visibly elsewhere): every Sunday
# Grandpa and I run his model trains in the basement; I push the red lever, he presses the whistle twice and says "all aboard,
# kiddo". Tonight the doorbell rang and he's up at the top of the stairs in the lit doorway (frame 1). A long grey finger presses the
# whistle twice and says it in his voice. Twist: the tiny painted people on the station platform turn round to face me. New location
# (basement train table) + new scene `trainset` (one source = a green enamel shop lamp) + new sfx `toot2` + new ambience `basement`.
# Hook 86.8 dont-other (alts 84.4 / 83.0 / 62.6 only-knows / 28.6 question).
TRAINSET = dict(
    slug="122-trainset", part=1, style="noir", title="Train Set", series="TRAIN SET, PART 1", amb="basement", amb_map=True, end=3.0,
    choice=(("PUSH IT", "pushit"), ("RUN UPSTAIRS", "runupstairs")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment push it, or run upstairs. Follow for Part 2.", pov_ok=("all aboard, kiddo",),
    shots=[
        dict(scene="trainset", hook="Don't push the lever. Grandpa's upstairs, but his train whistle just blew twice.", card="GRANDPA'S UPSTAIRS", card_y=1660,   # r2 (rendered 2027-01-01 15:29): 1500 touched the grey finger
             cam=[1.3, 1.4, 0.62, 0.4], sfx=["whoosh"], p=dict(grey=1.0, gpa=1.0)),
        dict(scene="trainset", text="Grandpa and I run his trains. Toot, toot... all aboard, kiddo.", cam=[1.05, 1.2, 0.5, 0.6],
             sfx=["toot2"], p=dict(gpahand=[0.0, 1.0], gpa=0.0)),
        dict(scene="trainset", text="Tonight the doorbell rang. He went up.", cam=[1.0, 1.1, 0.5, 0.5], keep=(300, 0, 900, 700), p=dict(view="door", gpa=1.0)),
        dict(scene="trainset", text="Then... toot, toot. Beside me.", cam=[1.15, 1.3, 0.55, 0.6], flash=True, sfx=["sting", "toot2"],
             p=dict(grey=[0.0, 1.0], tap=1, gpa=1.0)),
        dict(scene="trainset", text="All aboard, kiddo... in Grandpa's voice.", cam=[1.0, 1.1, 0.5, 0.5], fx=["shake"],
             sfx=["toot2"], p=dict(view="hand", grey=1.0, tap=1)),
        dict(scene="trainset", text="At the station... every tiny person turned to face me.", cam=[1.0, 1.1, 0.5, 0.5], sfx=["cloth"],
             keep=(120, 500, 780, 1100), p=dict(view="station", turn=[0.0, 1.0], gpa=1.0)),
        dict(scene="trainset", text="Push the lever... or run upstairs?", cam=[1.3, 1.4, 0.62, 0.4], fx=["red"],
             p=dict(grey=1.0, gpa=1.0), hold=0.4),
    ])
STORIES.append(TRAINSET)   # added 2027-01-01 14:29 (trainset scene + toot2 sfx + basement amb + story)


# 2027-01-01 17:29 run, Reel 123 Stargazing (fresh Part 1, top-3 shape): on every clear night Dad and I find Saturn with his telescope
# in the back yard; when he has it he taps the tube twice and says "there she is, kiddo". Tonight he's in the lit garage across the
# yard hunting for a lens (frame 1). Tap, tap beside me: a long grey finger on the tube, "there she is, kiddo" in Dad's voice. Twist:
# I look in the eyepiece and Saturn... blinks (an eye). New location (snowy back yard + telescope), new monster look (crouched grey
# thing on the dark side of the tripod), new twist (the planet is an eye). Scene `telescope`, sfx `scope_tap2`, amb `stargaze`.
STARGAZE = dict(
    slug="123-stargazing", part=1, style="noir", title="Stargazing", series="STARGAZING, PART 1", amb="stargaze", amb_map=True, end=3.0,
    choice=(("LOOK AGAIN", "lookagain"), ("RUN TO THE GARAGE", "runtothegarage")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment look again, or run to the garage. Follow for Part 2.", pov_ok=("there she is, kiddo",),
    shots=[
        dict(scene="telescope", hook="Don't look through the telescope. Dad's in the garage, but someone's tapping it.", card="DAD'S IN THE GARAGE", card_y=1430,
             cam=[1.3, 1.4, 0.5, 0.52], sfx=["whoosh"], p=dict(grey=1.0, dad=1.0, tap=1, eyes=1.0)),
        dict(scene="telescope", text="Every clear night, Dad finds Saturn. Tap, tap... there she is, kiddo.", cam=[1.05, 1.2, 0.6, 0.55],
             sfx=["scope_tap2"], p=dict(dadhand=1.0, dad=0.0)),   # r2: [0,1] over the whole shot meant the taps (0.30 / 0.62 s) sounded before his hand arrived
        dict(scene="telescope", text="Tonight he's digging in the garage.", cam=[1.0, 1.1, 0.5, 0.5], keep=(80, 560, 360, 920), p=dict(view="garage", dad=1.0)),
        dict(scene="telescope", text="Then... tap, tap. Beside me.", cam=[1.15, 1.3, 0.6, 0.55], flash=True, sfx=["sting", "scope_tap2"],
             p=dict(grey=[0.0, 1.0], tap=1, dad=1.0)),
        dict(scene="telescope", text="There she is, kiddo... in Dad's voice.", cam=[1.0, 1.1, 0.5, 0.5], fx=["shake"],
             sfx=["scope_tap2"], p=dict(view="hand", grey=1.0, tap=1, eyes=1.0)),
        dict(scene="telescope", text="I looked in. Saturn... blinked.", cam=[1.0, 1.1, 0.5, 0.5], sfx=["cloth"],
             p=dict(view="eyepiece", eye=[0.0, 1.0])),
        dict(scene="telescope", text="Look again... or run to the garage?", cam=[1.3, 1.4, 0.5, 0.52], fx=["red"],
             p=dict(grey=1.0, dad=1.0, eyes=1.0), hold=0.4),
    ])
STORIES.append(STARGAZE)   # added 2027-01-01 17:29 (telescope scene + scope_tap2 sfx + stargaze amb + story); stills r1

# 2027-01-01 20:29 run, Reel 124 Bounce Pass (fresh Part 1, top-3 shape): every night after dinner Dad and I shoot hoops in the
# shoveled driveway under the garage floodlight; before every pass he bounces the ball twice and says "your shot, Bean". Tonight his
# phone rang and he took it upstairs (lit bedroom window, frame 1). Bounce, bounce beside me: a long grey hand dribbling our ball,
# "your shot, Bean" in Dad's voice. Twist: I shoot and something on the garage roof catches it on the rim. New location (driveway
# hoop), new monster look (crouched thing in the dark past the light + a roof thing behind the backboard), new twist (the catch).
# Scene `hoops`, sfx `bounce2`, amb `hoopyard`. Hook 93.8 dont-away (breaks a 4x dont-other run; dont-away holds best, 38.5 %).
HOOPS = dict(
    slug="124-bouncepass", part=1, style="noir", title="Bounce Pass", series="BOUNCE PASS, PART 1", amb="hoopyard", amb_map=True, end=3.0,
    choice=(("ASK FOR IT", "askforit"), ("RUN INSIDE", "runinside")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment ask for it, or run inside. Follow for Part 2.", pov_ok=("your shot, bean",),
    shots=[
        dict(scene="hoops", hook="Don't take your pass. Dad's upstairs, but someone just bounced it twice.", card="DAD'S UPSTAIRS", card_y=1500,
             cam=[1.3, 1.4, 0.46, 0.47], sfx=["whoosh"], p=dict(grey=1.0, dad=1.0, tap=1, eyes=1.0)),
        dict(scene="hoops", text="Every night, Dad and I shoot hoops. Bounce, bounce... your shot, Bean.", cam=[1.05, 1.2, 0.62, 0.62],
             sfx=["bounce2"], p=dict(dadhand=1.0, dad=0.0)),
        dict(scene="hoops", text="Tonight his phone rang. He took it upstairs.", cam=[1.0, 1.1, 0.5, 0.5], p=dict(view="window", dad=1.0)),
        dict(scene="hoops", text="Then... bounce, bounce. Beside me.", cam=[1.15, 1.3, 0.62, 0.6], flash=True, sfx=["sting", "bounce2"],
             p=dict(grey=[0.0, 1.0], tap=1, dad=1.0)),
        dict(scene="hoops", text="Your shot, Bean... in Dad's voice.", cam=[1.0, 1.1, 0.5, 0.5], fx=["shake"],
             sfx=["bounce2"], p=dict(view="hand", grey=1.0, tap=1, eyes=1.0)),
        dict(scene="hoops", text="I threw it. Something on the roof... caught it.", cam=[1.0, 1.1, 0.5, 0.5], sfx=["cloth"],
             p=dict(view="hoop", catch=[0.0, 1.0])),
        dict(scene="hoops", text="Ask for it... or run inside?", cam=[1.3, 1.4, 0.46, 0.47], fx=["red"],
             p=dict(grey=1.0, dad=1.0, tap=1, eyes=1.0), hold=0.4),
    ])
STORIES.append(HOOPS)   # added 2027-01-01 20:29 (hoops scene + bounce2 sfx + hoopyard amb + story); stills r1

# 2027-01-02 07:29 run, Reel 127 Bounce Pass, Part 2 (prepped ahead: P1 157 v / 38.5 s avg watch on a 32 s Reel in ~2 h = people
# rewatch it; posts only if P1 reaches the 2x bar ~240 or votes arrive, else a fresh P1 takes the slot). No votes yet, so it takes
# ASK FOR IT without claiming a vote. I asked for the ball back; the roof thing dropped it; bounce, bounce, at my feet. The side door
# opens: the REAL Dad, on the phone, "Bean, who are you talking to?" But Dad is still in the upstairs window... waving. Hook formula
# only-knows (80.8; rotates off dont-away). New twist (two Dads; the window one is the copy), new light (warm doorway spill).
_BP2 = dict(dad=1.0, fake=1.0, doordad=1.0)
HOOPS2 = dict(
    slug="127-bouncepass", part=2, style="noir", title="Bounce Pass", series="BOUNCE PASS, PART 2", amb="hoopyard", amb_map=True, end=3.0,
    choice=(("RUN TO THE DOOR", "door"), ("PICK IT UP", "pickitup")), ask_foot="THE WINNER DECIDES PART 3",
    outro="Comment run to the door, or pick it up. Follow for Part 3.", pov_ok=("who are you talking to",),
    shots=[
        dict(scene="hoops", hook="Only Dad calls me Bean. Two of them just did.", card="TWO DADS", card_y=840,
             cam=[1.6, 1.7, 0.24, 0.42], sfx=["whoosh"], p=dict(_BP2)),
        dict(scene="hoops", text="I asked for the ball back. It let go.", cam=[1.0, 1.1, 0.5, 0.5], p=dict(view="hoop", catch=1.0)),
        dict(scene="hoops", text="Bounce, bounce. Right at my feet.", cam=[1.0, 1.1, 0.5, 0.5], sfx=["bounce2"], p=dict(view="hand", loose=1)),
        dict(scene="hoops", text="The side door opened. Dad.", cam=[1.0, 1.1, 0.5, 0.5], sfx=["cloth"],
             p=dict(view="door", doordad=[0.0, 1.0])),
        dict(scene="hoops", text="Bean... who are you talking to?", cam=[1.35, 1.5, 0.32, 0.42], p=dict(view="door", doordad=1.0)),
        dict(scene="hoops", text="But Dad... was still in the window. Waving.", cam=[1.0, 1.12, 0.5, 0.5], flash=True, fx=["shake"],
             sfx=["sting"], p=dict(view="window", dad=1.0, fake=1.0)),
        dict(scene="hoops", text="Run to the door... or pick up the ball?", cam=[1.6, 1.7, 0.24, 0.42], fx=["red"],
             p=dict(_BP2), hold=0.4),
    ])
STORIES.append(HOOPS2)   # added 2027-01-02 07:29 (hoops: door Dad, fake window Dad, loose ball); stills r1

# ------------------------------------------------------------------ Reel 79 First Foot, Part 2 (2027-01-01 23:29 run). DUE by the 2x rule
# (P1 248 v vs median 117.5 -> bar 235, holdsync DUE CHECK). No votes, so it takes KEEP IT SHUT (what Dad asked) without claiming a vote.
# Same front hall at 12:01 (serial look, new beats): the cellar fingers slide back; Dad knocks on the FRONT glass, three slow, a sharp
# fist on the frost (new `gknock`); he holds up his hand and it's EMPTY (new `coalhand` 0 = open palm); his coal is the one on my
# floor; FLASH: the cellar knocks back the same three; Dad's voice from the CELLAR: "Kiddo, don't. That's not me out there."
# Vote FRONT DOOR / CELLAR DOOR (which one is Dad). Hook other 100.0. sfx glassknock3 (new) vs slowknock3 = two doors, two sounds.
FF2_KEEP = (330, 560, 885, 1560)
FIRSTFOOT2 = dict(
    slug="79-first-foot", part=2, style="noir", title="First Foot, Part 2", series="FIRST FOOT, PART 2", amb="nyehall", amb_map=True, end=3.0,
    choice=(("FRONT DOOR", "front"), ("CELLAR DOOR", "cellar")), ask_foot="THE WINNER DECIDES PART 3",
    outro="Comment front door, or cellar door. Follow for Part 3.",
    shots=[
        dict(scene="firstfoot", hook="Don't let Dad in. His coal is already on your floor.", card="DAD'S COAL IS ON YOUR FLOOR", card_y=1150,
             cam=[1.32, 1.38, 0.62, 0.62], keep=FF2_KEEP, sfx=["glassknock3"], p=dict(dad=1, gknock=1, coalhand=0, coal=1, coalk=1.5, eyes=1, fw=1.0)),
        dict(scene="firstfoot", text="I kept the cellar shut.", cam=[1.6, 1.75, 0.72, 0.86],
             p=dict(dad=1, fingers=[1.0, 0.0], coal=1, coalk=1.5, fw=0.9)),
        dict(scene="firstfoot", text="Twelve oh one. Dad knocked. Three, slow.", cam=[1.5, 1.6, 0.5, 0.45], sfx=["glassknock3"],
             p=dict(dad=1, gknock=1, coal=1, coalk=1.5, fw=1.0)),
        dict(scene="firstfoot", text="He held up his hand... empty.", cam=[1.9, 2.0, 0.52, 0.42], p=dict(dad=1, coalhand=[1.0, 0.0], coal=1, coalk=1.5, fw=1.1)),
        dict(scene="firstfoot", text="His coal was on my floor.", cam=[1.6, 1.75, 0.5, 0.86], p=dict(dad=1, coalhand=0, coal=1, coalk=1.5, fw=0.9)),
        dict(scene="firstfoot", text="Then... the cellar knocked back.", cam=[1.45, 1.6, 0.74, 0.70], flash=True, fx=["shake"],
             sfx=["slowknock3", "sting"], p=dict(dad=1, coalhand=0, knock=1, coal=1, coalk=1.5, eyes=1, fw=1.0)),
        dict(scene="firstfoot", say="Kiddo, don't. That's not me out there.", voice="dad", cam=[1.6, 1.75, 0.72, 0.86], fx=["red"],
             p=dict(dad=1, coalhand=0, coal=1, coalk=1.5, eyes=1, fw=0.8)),
        dict(scene="firstfoot", text="Front door... or cellar door?", cam=[1.32, 1.38, 0.62, 0.62], keep=FF2_KEEP, fx=["red"], sfx=["glassknock3"],
             p=dict(dad=1, gknock=1, coalhand=0, coal=1, coalk=1.5, eyes=1, fw=1.0), hold=0.4),
    ])
STORIES.append(FIRSTFOOT2)   # added 2027-01-01 23:29 (Part 2 due by the 2x rule; gknock + coalhand + glassknock3); r3 00:29 peak shot reframed + visible cellar knock

# ------------------------------------------------------------------ Reel 125 Porch Light, Part 1 (2027-01-02 04:29 run): fresh Part 1 for ~08:29 UTC.
# Top-3 shape (Chair Count / First Foot / Thumbs Up): trusted person AWAY but VISIBLE (Mom at the lit kitchen window, frame 1), her own
# ritual, the copy SEEN beside the ritual object. Every school morning I wait for the bus at the end of our driveway in the dark; when
# Mom sees the bus lights over the hill she flicks the porch light twice. Today it flicks twice, the road is dark, Mom's holding her
# coffee with BOTH hands: a long WHITE hand from the dark end of the porch is cupping the lantern. Twist: the streetlight over ME
# flickers twice, the same white fingers curled over its head. New location (pre-dawn curb + house front + porch), new look (navy
# pre-dawn sky, sodium streetlight), new monster look (birch-white arm + pale tilted face), new twist (it moves to my light).
# Scene `busstop`, sfx `lampflick2`, amb `busstop`. Hook 84.2 dont-away. Vote RUN HOME / WAIT FOR THE BUS.
_PLP = dict(mom=1.0, arm=1.0, cup=1, face=0.6, porch=1.0)
PORCHLIGHT = dict(
    slug="125-porchlight", part=1, style="noir", title="Porch Light", series="PORCH LIGHT, PART 1", amb="busstop", amb_map=True, end=3.0,
    choice=(("RUN HOME", "runhome"), ("WAIT FOR THE BUS", "wait")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment run home, or wait for the bus. Follow for Part 2.",
    shots=[
        dict(scene="busstop", hook="Don't run home. Mom's at the window, but someone flicked your porch light.", card="MOM'S AT THE WINDOW",
             card_y=300, cam=[1.30, 1.36, 0.50, 0.50], sfx=["lampflick2"], p=dict(_PLP)),
        dict(scene="busstop", text="Every morning, Mom flicks the porch light twice for my bus.", cam=[1.15, 1.3, 0.45, 0.52],
             sfx=["switch2"], p=dict(mom=1.0, porch=1.0, blink=1)),
        dict(scene="busstop", text="Today it flicked twice.", cam=[1.0, 1.1, 0.5, 0.5], sfx=["lampflick2"], p=dict(view="porch", porch=1.0, blink=1)),
        dict(scene="busstop", text="No bus.", cam=[1.0, 1.08, 0.5, 0.55], p=dict(view="road")),
        dict(scene="busstop", text="But Mom's hands... were both on her mug.", cam=[1.0, 1.1, 0.5, 0.5], p=dict(view="window", mom=1.0)),
        dict(scene="busstop", text="Then... a white hand reached out of the dark.", cam=[1.25, 1.45, 0.64, 0.48], flash=True, fx=["shake"],
             sfx=["sting"], p=dict(mom=1.0, porch=1.0, arm=[0.0, 1.0], face=[0.0, 0.8])),
        dict(scene="busstop", text="And the streetlight above me... flickered.", cam=[1.0, 1.12, 0.5, 0.5], fx=["shake"], sfx=["lampflick2"],
             p=dict(view="street", above=[0.0, 1.0], sflick=1, porch=1.0)),
        dict(scene="busstop", text="Run home... or wait for the bus?", cam=[1.30, 1.34, 0.50, 0.50], fx=["red"],
             p=dict(_PLP, above=1.0), hold=0.4),
    ])
STORIES.append(PORCHLIGHT)   # added 2027-01-02 04:29 (busstop scene + lampflick2 sfx + busstop amb + story); stills r1

# 126 Three Kings, Part 1 (script drafted 2027-01-02 06:29 UTC run; scene `shoehall` NOT BUILT YET -> build by Jan 4, post Jan 5 US evening)
# Top-3 shape: Abuela's real Three Kings' Eve ritual (shoes + shoebox of grass for the camels, she whispers "ya vienen"); Abuela AWAY
# but VISIBLE (through the front-door glass, in the car with the headlights on, scraping the windshield); the copy SEEN in frame 1
# (a long grey hand sliding a gift into my shoe). Twist: the wet tracks in the hall are FOUR camels, not three. New location (front hall
# + shoes + shoebox + door glass to the driveway), new look (warm hall lamp vs blue headlight spill), new monster (grey, too-long wrist
# wrapped in gold paper scraps). Hook 84.2 dont-away. Vote OPEN IT / RUN TO ABUELA.
_TKP = dict(abuela=1.0, arm=1.0, gift=1.0, car=1.0)
THREEKINGS = dict(
    slug="126-threekings", part=1, style="noir", title="Three Kings", series="THREE KINGS, PART 1", amb="shoehall", amb_map=True, end=3.0,
    choice=(("OPEN IT", "openit"), ("RUN TO ABUELA", "runabuela")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment open it, or run to Abuela. Follow for Part 2.",
    shots=[
        dict(scene="shoehall", hook="Don't open the gift. Abuela's in the car, but someone filled your shoe.", card="ABUELA'S IN THE CAR",
             card_y=740, cam=[1.45, 1.50, 0.50, 0.60], p=dict(_TKP)),
        dict(scene="shoehall", text="Three Kings night, Abuela sets out my shoes.", cam=[1.1, 1.25, 0.5, 0.6],
             p=dict(abuela=1.0, view="hall")),
        dict(scene="shoehall", text="And grass for the camels.", cam=[1.0, 1.1, 0.5, 0.6], p=dict(view="box")),
        dict(scene="shoehall", text="Tonight she's out warming the car.", cam=[1.0, 1.1, 0.5, 0.45], p=dict(view="door", car=1.0)),
        dict(scene="shoehall", text="Then the grass... crunched.", cam=[1.0, 1.12, 0.5, 0.6], sfx=["grasscrunch@0.32s"], p=dict(view="box", chew=1)),
        dict(scene="shoehall", text="A grey hand... slid a gift into my shoe.", cam=[1.25, 1.45, 0.5, 0.62], flash=True, fx=["shake"],
             sfx=["sting", "giftdrop@0.8"], p=dict(abuela=1.0, car=1.0, arm=[0.55, 1.0], gift=[0.25, 1.0])),
        dict(scene="shoehall", text="The wet tracks... four camels. Not three.", cam=[1.0, 1.12, 0.5, 0.7],
             p=dict(view="tracks")),
        dict(scene="shoehall", text="Open it... or run to Abuela?", cam=[1.45, 1.48, 0.50, 0.60], fx=["red"], p=dict(_TKP), hold=0.4),
    ])
STORIES.append(THREEKINGS)  # enabled 2027-01-02 11:29 (scene+amb built); was: enable once scene `shoehall` + amb exist (build by Jan 4)

# 128 Oven Knock, Part 1 (2027-01-02 09:29 UTC run; fresh P1 for the ~11:29 slot unless Bounce Pass P1 earns its Part 2 first)
# Top-3 shape: Mom's real snow-day ritual (she knocks twice on the oven glass when the cinnamon rolls are ready: "they're ready,
# bug"); Mom AWAY but VISIBLE (asleep on the couch through the doorway, TV light); the copy SEEN in frame 1 (a grey hand pressed flat
# on the INSIDE of the lit oven window). Twist: Mom's eyes are open and she puts a finger to her lips (she knows; new twist, no
# phone/text). New location (dark kitchen lit from inside the oven), new look (orange appliance key vs blue TV), new monster (dark
# grey silhouette hand inside the oven). Loop: last shot = the hook framing with the oven door now open an inch.
# Scene `ovenlight`, sfx `ovenknock2`, amb `ovenkitchen`. Hook 84.4 dont-away. Vote STAY QUIET / RUN TO MOM.
_OKP = dict(mom=1.0, hand=1.0)
OVENKNOCK = dict(
    slug="128-ovenknock", part=1, style="noir", title="Oven Knock", series="OVEN KNOCK, PART 1", amb="ovenkitchen", amb_map=True, end=3.0,
    choice=(("STAY QUIET", "quiet"), ("RUN TO MOM", "runmom")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment stay quiet, or run to Mom. Follow for Part 2.",
    shots=[
        dict(scene="ovenlight", hook="Don't open the oven. Mom's asleep, but someone knocked from inside.", card="MOM'S ASLEEP",
             card_y=620, cam=[1.30, 1.36, 0.46, 0.62], sfx=["ovenknock2"], p=dict(_OKP, knock=1)),
        dict(scene="ovenlight", text="When our cinnamon rolls are ready, Mom knocks twice on the oven.",
             cam=[1.0, 1.1, 0.5, 0.55], p=dict(view="oven", mom=1.0)),
        dict(scene="ovenlight", text="Tonight she fell asleep... before the timer.", cam=[1.0, 1.08, 0.5, 0.5],
             p=dict(view="couch", mom=1.0)),
        dict(scene="ovenlight", text="Then... knock, knock.", cam=[1.0, 1.06, 0.5, 0.5], sfx=["ovenknock2"],
             p=dict(view="oven", hand=[0.0, 0.3], knock=1)),
        dict(scene="ovenlight", text="\"They're ready, bug.\" In Mom's voice.", cam=[1.1, 1.2, 0.45, 0.5], p=dict(mom=1.0, hand=0.3)),
        dict(scene="ovenlight", text="A grey hand... was pressed inside the glass.", cam=[1.2, 1.4, 0.5, 0.5], flash=True,
             fx=["shake"], sfx=["sting"], p=dict(view="oven", hand=[0.3, 1.0])),
        dict(scene="ovenlight", text="Mom's eyes... were open.", cam=[1.0, 1.1, 0.5, 0.5], p=dict(view="couch", mom=1.0, eyes=[0.0, 1.0])),
        dict(scene="ovenlight", text="She put a finger... to her lips.", cam=[1.35, 1.5, 0.5, 0.44], p=dict(view="couch", mom=1.0, eyes=1.0, shh=[0.0, 1.0])),
        dict(scene="ovenlight", text="Stay quiet... or run to Mom?", cam=[1.30, 1.34, 0.46, 0.62], fx=["red"],
             p=dict(_OKP, eyes=1.0, shh=1.0, ajar=[0.0, 1.0]), hold=0.4),
    ])
STORIES.append(OVENKNOCK)   # added 2027-01-02 09:29 (ovenlight scene + ovenknock2 sfx + ovenkitchen amb + story); stills r1

# 129 Snowman, Part 1 (2027-01-02 12:29 UTC run; fresh P1 for the ~14:29 slot unless Bounce Pass P1 earns its Part 2 first)
# Top-3 shape: Dad's first-snow ritual (he finishes our snowman with two taps on the carrot nose: "say hi, Pickle"); Dad AWAY but
# VISIBLE (in the lit front window with a cocoa mug, waving); the copy SEEN in frame 1 (a long grey arm has come OUT of the snowman's
# middle and its finger is on the carrot). Twist: we built him my size; he's taller than Dad now (new twist: the thing grows; no
# phone/text). New location (front yard in fresh snow), new look (warm window key vs blue snow), new monster (something living
# inside the snowman). Loop: last shot = the hook framing, the snowman grown and its head turned to face me.
# Scene `snowman`, sfx `carrot_tap2`, amb `frontsnow`. Hook 79.4 only-knows (rotated off dont-away). Vote KNOCK IT DOWN / RUN INSIDE.
_SMP = dict(dad=1.0, hand=1.0)
SNOWMAN = dict(
    slug="129-snowman", part=1, style="noir", title="Snowman", series="SNOWMAN, PART 1", amb="frontsnow", amb_map=True, end=3.0,
    choice=(("KNOCK IT DOWN", "knock"), ("RUN INSIDE", "runin")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment knock it down, or run inside. Follow for Part 2.",
    shots=[
        dict(scene="snowman", hook="Only Dad taps our snowman's nose twice. He's inside.", card="DAD'S INSIDE",
             card_y=330, cam=[1.45, 1.50, 0.47, 0.50], sfx=["carrot_tap2"], p=dict(_SMP, tap=1)),
        dict(scene="snowman", text="Every first snow, we build him. Dad always does the nose.",
             cam=[1.0, 1.1, 0.5, 0.5], p=dict(view="nose")),
        dict(scene="snowman", text="Tonight Dad went in for cocoa.", cam=[1.0, 1.08, 0.5, 0.5], p=dict(view="window", dad=1.0)),
        dict(scene="snowman", text="Then... tap, tap.", cam=[1.0, 1.06, 0.5, 0.5], sfx=["carrot_tap2"],
             p=dict(view="nose", hand=[0.62, 0.8], tap=1)),
        dict(scene="snowman", text="\"Say hi, Pickle.\" In Dad's voice.", cam=[1.0, 1.08, 0.5, 0.5], p=dict(view="window", dad=1.0)),
        dict(scene="snowman", text="A grey arm... came out of the snowman.", cam=[1.1, 1.3, 0.5, 0.5], flash=True,
             fx=["shake"], sfx=["sting"], p=dict(view="hand", hand=[0.8, 1.0])),
        dict(scene="snowman", text="We built him my size.", cam=[1.0, 1.05, 0.42, 0.55], p=dict(_SMP, grow=[0.0, 0.25])),
        dict(scene="snowman", text="He's taller than Dad now.", cam=[1.0, 1.0, 0.45, 0.45], p=dict(_SMP, grow=[0.25, 1.0])),
        dict(scene="snowman", text="Knock it down... or run inside?", cam=[1.45, 1.48, 0.47, 0.44], fx=["red"],
             p=dict(_SMP, grow=1.0, turn=[0.0, 1.0]), hold=0.4),
    ])
STORIES.append(SNOWMAN)     # added 2027-01-02 12:29 (snowman scene + carrot_tap2 sfx + frontsnow amb + story); stills r1

# 130 Pump Four, Part 1 (2027-01-02 15:29 UTC run; fresh P1 for the ~17:29 slot unless Bounce Pass P1 earns its Part 2 first)
# Top-3 shape: Dad's road-trip ritual (at pump four, when the tank's full, he taps the car roof twice right over my head: "full tank,
# Bug"); Dad AWAY but VISIBLE (inside the store at the counter, red coffee cup, waving); the copy SEEN in frame 1 (a pale upside-down
# face hanging over my window from the roof + grey fingers curled over the glass). NEW location (a gas station at night, back seat),
# NEW look (white-green fluorescent canopy key, warm store window), NEW monster (the thing riding on the car roof, face first, no
# grey-arm-out-of-an-object again), NEW twist (the car sinks on its springs: it is heavy, and it's staying). Loop: the hook framing.
# Scene `gasstop`, sfx `rooftap2`, amb `gasstation`. Hook 84.4 dont-away (rotated off only-knows). Vote LOCK THE DOORS / HONK FOR DAD.
_GZP = dict(dad=1.0, face=1.0, fingers=1.0)
PUMPFOUR = dict(
    slug="130-pumpfour", part=1, style="noir", title="Pump Four", series="PUMP FOUR, PART 1", amb="gasstation", amb_map=True, end=3.0,
    choice=(("LOCK THE DOORS", "lock"), ("HONK FOR DAD", "honk")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment lock the doors, or honk for Dad. Follow for Part 2.",
    shots=[
        dict(scene="gasstop", hook="Don't look up. Dad's inside, but something tapped our roof.", card="DAD'S INSIDE",
             card_y=1300, cam=[1.32, 1.38, 0.52, 0.33], sfx=["rooftap2"], p=dict(_GZP, tap=1, fog=1.0)),
        dict(scene="gasstop", text="Every drive home, we stop at pump four.", cam=[1.0, 1.08, 0.5, 0.42], p=dict(dad=1.0)),
        dict(scene="gasstop", text="Dad taps the roof twice. \"Full tank, Bug.\"", cam=[1.0, 1.06, 0.5, 0.5], sfx=["rooftap2"],
             p=dict(view="roof", tap=1)),
        dict(scene="gasstop", text="Then... tap, tap. Over my head.", cam=[1.5, 1.6, 0.42, 0.18], sfx=["rooftap2"],
             p=dict(tap=1, dad=1.0, fingers=[0.0, 0.7])),
        dict(scene="gasstop", text="\"Full tank, Bug.\" But Dad's at the counter.", cam=[1.0, 1.08, 0.5, 0.5], p=dict(view="store", dad=1.0)),
        dict(scene="gasstop", text="Something on our roof... was looking in.", cam=[1.0, 1.2, 0.5, 0.5], flash=True,
             fx=["shake"], sfx=["sting"], cap_y=1380, p=dict(view="face", face=[0.55, 1.0], fingers=1.0, fog=[0.0, 1.0])),
        dict(scene="gasstop", text="Then the whole car... sank.", cam=[1.0, 1.04, 0.5, 0.42], p=dict(_GZP, sink=[0.0, 1.0], fog=1.0)),
        dict(scene="gasstop", text="Lock the doors... or honk for Dad?", cam=[1.32, 1.36, 0.52, 0.33], fx=["red"],
             p=dict(_GZP, sink=1.0, fog=1.0), hold=0.4),
    ])
STORIES.append(PUMPFOUR)    # added 2027-01-02 15:29 (gasstop scene + rooftap2 sfx + gasstation amb + story); stills r1

# 131 Shark Glass, Part 1 (2027-01-02 17:29 UTC run; fresh P1 for the ~20:29 slot)
# Top-3 shape: Grandpa's birthday ritual (at the big shark tank he taps the glass twice: "say hi, minnow"); Grandpa AWAY but VISIBLE
# (in the lit gift-shop arch, hugging a plush shark, waving); the copy SEEN in frame 1 (a grey hand pressed flat on the INSIDE of the
# tank). NEW location (an aquarium hall), NEW look (cold blue tank key with moving caustics, warm arch), NEW monster (something in
# the tank that every shark is afraid of), NEW twist (the sharks all swim away from it). Loop: the hook framing, tank empty.
# Scene `aquarium`, sfx `glasstap2`, amb `aquarium`. Hook 84.2 dont-away. Vote TAP BACK / RUN TO GRANDPA.
_AQP = dict(grandpa=1.0, hand=1.0)
SHARKGLASS = dict(
    slug="131-sharkglass", part=1, style="noir", title="Shark Glass", series="SHARK GLASS, PART 1", amb="aquarium", amb_map=True, end=3.0,
    choice=(("TAP BACK", "tapback"), ("RUN TO GRANDPA", "rungrandpa")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment tap back, or run to Grandpa. Follow for Part 2.",
    shots=[
        dict(scene="aquarium", hook="Don't tap back. Grandpa's in the gift shop, but something tapped your glass.", card="GRANDPA'S IN THE GIFT SHOP",
             card_y=1380, cam=[1.35, 1.40, 0.60, 0.47], sfx=["glasstap2"], p=dict(_AQP, tap=1)),
        dict(scene="aquarium", text="Every birthday, Grandpa taps the tank twice. \"Say hi, minnow.\"", cam=[1.0, 1.08, 0.5, 0.5],
             sfx=["glasstap2"], p=dict(view="tank")),
        dict(scene="aquarium", text="Today he went to buy my shark.", cam=[1.0, 1.08, 0.5, 0.5], p=dict(view="shop", grandpa=1.0)),
        dict(scene="aquarium", text="Then... tap, tap. From inside the glass.", cam=[1.0, 1.2, 0.5, 0.5], flash=True,
             fx=["shake"], sfx=["glasstap2", "sting@0.5"], cap_y=1380, p=dict(view="hand", hand=[0.55, 1.0], tap=1)),
        dict(scene="aquarium", text="\"Say hi, minnow,\" in Grandpa's voice.", cam=[1.0, 1.08, 0.5, 0.5], p=dict(view="shop", grandpa=1.0)),
        dict(scene="aquarium", text="And every fish... swam away from it.", cam=[1.0, 1.04, 0.5, 0.5], p=dict(_AQP, flee=[0.0, 1.0])),
        dict(scene="aquarium", text="Tap back... or run to Grandpa?", cam=[1.35, 1.38, 0.60, 0.47], fx=["red"],
             p=dict(_AQP, sharks=0.0), hold=0.4),
    ])
STORIES.append(SHARKGLASS)  # added 2027-01-02 17:29 (aquarium scene + glasstap2 sfx + aquarium amb + story); r2: hook/loop cx 0.55 -> 0.60 (Grandpa clipped)

# 132 Lighthouse, Part 1 (2027-01-02 18:29 UTC run: SCRIPT ONLY; scene `lighthouse` to build at the 19:29/21:29 runs for the ~23:39 slot)
# Top-3 shape with a LIGHT ritual instead of another tap: every night at nine Grandpa, the keeper across the bay, flashes the big
# lamp twice at my window ("goodnight, Skipper" - the signal means it). Tonight he's sleeping over, VISIBLE in our lit kitchen doorway
# with his cocoa, waving. Blink, blink: a tall thin figure stands INSIDE the lantern room, backlit by the lens (no grey hand this time).
# Twist: the beam stops turning and stays on my window. Loop: hook framing, beam locked on the window, red.
# NEW location (bedroom window over a night bay + lighthouse), NEW look (rotating beam sweeping fog, moonlit water, warm kitchen
# doorway as the second source), NEW monster (a silhouette in the lamp). Hook 76.4 only-knows (rotates off two dont-aways in a row;
# alts 84.4 dont-away / 61.8 never / 32.8 question). Vote CLOSE THE CURTAINS / RUN TO GRANDPA. Not in STORIES until the scene exists:
# DRY with ALT=LIGHTHOUSE ONLY=132-lighthouse PART=1.
_LHP = dict(grandpa=1.0, figure=1.0)
LIGHTHOUSE = dict(
    slug="132-lighthouse", part=1, style="noir", title="Lighthouse", series="LIGHTHOUSE, PART 1", amb="bayhouse", amb_map=True, end=3.0,
    choice=(("CLOSE THE CURTAINS", "curtains"), ("RUN TO GRANDPA", "rungrandpa")), ask_foot="THE WINNER DECIDES PART 2",
    outro="Comment close the curtains, or run to Grandpa. Follow for Part 2.",
    shots=[
        dict(scene="lighthouse", hook="Only Grandpa blinks the lighthouse goodnight. He's in our kitchen.", card="GRANDPA'S IN OUR KITCHEN",
             card_y=1380, cam=[1.35, 1.40, 0.42, 0.45], sfx=["lampclunk"], p=dict(_LHP, blink=1, beam="window")),
        dict(scene="lighthouse", text="Every night at nine, he flashes the lamp twice at my window.", cam=[1.0, 1.08, 0.5, 0.5],
             sfx=["lampclunk"], p=dict(view="bay", blink=1)),
        dict(scene="lighthouse", text="Tonight he's in the kitchen with his cocoa.", cam=[1.0, 1.08, 0.5, 0.5],
             p=dict(view="kitchen", grandpa=1.0)),
        dict(scene="lighthouse", text="Then... blink, blink. Someone's standing in the lamp.", cam=[1.0, 1.2, 0.5, 0.4], flash=True,
             fx=["shake"], sfx=["lampclunk", "sting@0.5"], cap_y=1380, p=dict(view="lamp", figure=[0.55, 1.0], blink=1)),
        dict(scene="lighthouse", text="Grandpa's mug... hit the floor.", cam=[1.0, 1.08, 0.5, 0.5], p=dict(view="kitchen", grandpa=1.0, drop=[0.2, 1.0])),
        dict(scene="lighthouse", text="And the light... stopped. It's on me.", cam=[1.0, 1.04, 0.5, 0.5], p=dict(_LHP, beam=[0.0, 1.0])),
        dict(scene="lighthouse", text="Close the curtains... or run to Grandpa?", cam=[1.35, 1.38, 0.42, 0.45], fx=["red"],
             p=dict(_LHP, beam="window"), hold=0.4),
    ])
