"""Independent small portrait authoring fixture for the production CLI."""
import argparse
from animation_kit.authoring import beat, ellipse, group, rect, save, shot, story, text, track, polygon

def make_story():
    brief = "A five-second silent portrait animation: a small wheeled delivery robot waits on the left pavement for a red crossing light, sees it turn green, then rolls over the marked crossing and settles on the right pavement."
    doc=story(brief,[("wait","The wheeled robot clearly waits on the left under a red light."),("signal","The red light visibly switches to green before the robot moves."),("cross","The same robot rolls along the crossing and comes to rest on the far pavement.")],title="The little delivery",format="portrait")
    doc["frames"]=120
    doc["direction"]={
      "schema_version":"kit.direction/1.0","brief":brief,"mode":"narrative",
      "premise":"A small delivery robot waits for a signal before crossing a quiet road.",
      "answers":{
        "who":"One mustard-yellow delivery robot with a blue visor, parcel chest, aerial and two dark wheels.",
        "what":"The robot holds at a red crossing light, then drives across the road after it becomes green.",
        "when":"One continuous five-second encounter, with distinct waits, signal change, crossing and final hold.",
        "where":"Left and right pavements beside a vertical dark street and a wide painted crossing.",
        "why":"The robot needs to deliver its parcel on the opposite side, but its crossing signal is red.",
        "how":"The signal changes in place while the wheeled robot stays put; it only begins crossing after green."
      },
      "story_text":"A little parcel robot reaches the left pavement. Its two black wheels are parked next to the striped crossing, and the crossing light is red. It faces the far pavement with its parcel secured to its body. The signal changes from red to green, and after a clear beat the robot drives straight along the stripes. It reaches the right pavement, stops its rolling wheels, and holds there with its parcel still attached.",
      "beats":[
        {"id":"wait","role":"setup","cause":"The parcel robot reaches the crossing while its light is red.","visible_action":"Hold the robot completely still at the left edge of the zebra crossing.","change":"The robot waits rather than rolling into the road."},
        {"id":"signal","role":"turn","cause":"The crossing signal switches its active lamp from red to green.","visible_action":"Extinguish the upper red lamp and illuminate the lower green lamp while the robot still waits.","change":"The robot is ready to cross, with a visible delay before motion."},
        {"id":"cross","role":"resolution","cause":"The signal remains green, allowing the robot to continue toward its destination.","visible_action":"Roll the robot and wheel spokes over the crossing, then stop at the right pavement.","change":"The robot has reached the far side with the same parcel."}
      ],
      "shots":[{"id":"crossing","beats":["wait","signal","cross"],"seconds":5,"framing":"Keep left and right pavement, crossing stripes, and both signal lamps in the same portrait shot.","action":"Show the parked robot, signal transition, rolling motion and stable destination.","reaction":"The robot waits briefly after the signal changes, then starts and eases to rest.","continuity_in":"Park the original robot on the left pavement with a red signal and parcel intact.","continuity_out":"Hold the same robot on the right pavement with green still displayed and wheels still.","dialogue":""}],
      "self_review":[
        {"focus":"motivation","question":"Why does the robot wait rather than drive directly to its destination?","answer":"Its parcel and opposite-side destination establish the simple delivery task, while the red signal gives a visible reason to stop.","verdict":"pass","revision":""},
        {"focus":"causality","question":"Can a viewer see that the signal causes the movement?","answer":"Red and green occupy separate fixed lamps. Green appears while the robot still holds, and only then does the robot begin its crossing.","verdict":"pass","revision":""},
        {"focus":"stakes","question":"Is the obstacle clear enough without traffic or narration?","answer":"The dark road visibly separates the two pavements, and the marked crossing plus signal make the wait specific to that obstacle.","verdict":"pass","revision":""},
        {"focus":"clarity","question":"Can the audience understand the event without the title?","answer":"The colored signal, painted crossing, stationary and then rolling parcel robot are all visible within the same shot.","verdict":"pass","revision":""},
        {"focus":"ending","question":"How do viewers recognize that the robot arrived?","answer":"The robot clears the last road boundary onto the right pavement and the wheels stop rotating for a final hold.","verdict":"pass","revision":""},
        {"focus":"filmability","question":"Does this require a physical simulation or a contact solver?","answer":"The wheels and parcel share the robot's group. Position and wheel rotation tracks suffice for a readable stylized side view.","verdict":"pass","revision":""}
      ]
    }
    nodes=[
        rect("pavement",540,960,"#cad1c7"),
        rect("road",260,960,"#314552",x=140,y=0),
        rect("left-curb",6,960,"#e8dcb6",x=134,y=0),
        rect("right-curb",6,960,"#e8dcb6",x=400,y=0),
    ]
    # Dashed center line outside the crosswalk.
    for i,y in enumerate([30,150,270,690,810,930]):
        nodes.append(rect(f"lane-{i}",5,48,"#8393a1",x=267,y=y))
    for i,x in enumerate(range(155,390,32)):
        nodes.append(rect(f"zebra-{i}",18,155,"#f8f2d8",x=x,y=444))
    # Fixed signal, dark housings, red then green.
    nodes.extend([
      rect("signal-pole",9,83,"#566375",x=445,y=313),
      rect("signal",64,122,"#142f3c",x=417,y=192,radius=12),
      ellipse("red-dark",23,23,"#513537",x=449,y=222),
      ellipse("red-light",21,21,"#ff5964",x=449,y=222,opacity=track((0,1),(38,0,"hold"))),
      ellipse("green-dark",23,23,"#25473f",x=449,y=281),
      ellipse("green-light",21,21,"#6eeaaa",x=449,y=281,opacity=track((0,0),(38,1,"hold"))),
      polygon("stop-line",[(14,0),(14,10),(0,10),(0,0)],"#e7b659",x=117,y=530),
    ])
    # Distinct original wheeled delivery robot, side-on with parcel and antenna.
    wheeltrack=track((0,0),(48,0),(98,1467,"smooth"),(119,1467))
    def wheel(which,x):
      return group(which,ellipse(which+"-tire",15,15,"#172b3c"),
        ellipse(which+"-hub",8,8,"#c7d4d4"),
        rect(which+"-spoke",16,3,"#233a46",x=-8,y=-1.5),
        x=x,y=25,rotation=wheeltrack)
    nodes.append(group("robot",
      ellipse("robot-shadow",44,8,"#8f9d9d",x=0,y=40,opacity=.5),
      rect("robot-chassis",76,35,"#d59b46",x=-38,y=-14,radius=9),
      rect("robot-box",47,38,"#f3d7a4",x=-34,y=-42,radius=5),
      rect("parcel-tape",8,38,"#a67a44",x=-12,y=-42),
      rect("robot-head",36,29,"#ffe089",x=6,y=-48,radius=8),
      rect("robot-visor",23,12,"#244e5e",x=13,y=-42,radius=4),
      ellipse("robot-eye",3,3,"#a9f6ef",x=29,y=-36),
      rect("antenna",3,13,"#29404b",x=21,y=-60),
      ellipse("antenna-tip",5,5,"#ffcc82",x=22,y=-61),
      wheel("left-wheel",-24),wheel("right-wheel",24),
      x=track((0,79),(48,79),(98,463,"smooth"),(119,463)),y=505
    ))
    doc["shots"]=[shot("crossing",0,120,"Observe the light change before the robot crosses.","#c4cec8",*nodes)]
    doc["beats"]=[
      beat("wait","crossing",12,"Red is lit, robot is stationary on left pavement.",["wait"],["robot","red-light"]),
      beat("signal","crossing",42,"Green is lit before the robot begins rolling.",["signal"],["robot","green-light"]),
      beat("crossing-moving","crossing",73,"Robot rolls through striped crossing under green.",["cross"],["robot","zebra-3","green-light"]),
      beat("arrived","crossing",110,"The robot has settled onto right pavement.",["cross"],["robot","green-light"])
    ]
    return doc

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("destination")
    save(make_story(),p.parse_args().destination)
