"""Author an original silent 3-second portrait motion study (not a production preset)."""
import argparse
from animation_kit.authoring import beat, ellipse, rect, save, shot, story, text, track


def make_story():
    prompt = "Make a vertical motion study showing two disks lining up to leave a ring."
    doc = story(prompt, [("align", "A dark disk crosses a bright one; a ring remains when centered.")],
                title="Alignment / Field study 01", format="portrait")
    doc["frames"] = 72
    doc["direction"] = {
        "schema_version": "kit.direction/1.0", "brief": prompt, "mode": "abstract",
        "premise": "Two disks align to reveal a narrow amber ring.",
        "answers": {
            "who": "One amber disk and one smaller slate disk.",
            "what": "An offset pair of disks becomes a concentric ring.",
            "when": "A short offset hold, a slide, and a final held alignment.",
            "where": "A tall field-note page with a fixed central target.",
            "why": "The small remaining rim makes precise alignment obvious.",
            "how": "Slide the foreground disk toward a stationary brighter disk."
        },
        "story_text": "An amber disk sits on a ruled field. A smaller slate disk waits to its left, barely touching it. The slate disk slides across the amber face until their centers line up. A thin bright rim remains around the still, dark center.",
        "beats": [{"id":"register","role":"explanation","cause":"The two disks begin offset.",
                   "visible_action":"The slate disk slides to the center of the amber disk.",
                   "change":"A narrow continuous ring replaces the offset pair."}],
        "shots": [{"id":"field","beats":["register"],"seconds":3,
                   "framing":"An uncut portrait page separates the title, motion and timing rail.",
                   "action":"Hold the bright disk fixed while the dark disk moves from left to center.",
                   "reaction":"The long final hold allows time to see the rim.",
                   "continuity_in":"Begin with the two disks horizontally offset.",
                   "continuity_out":"End with their centers exactly aligned.","dialogue":""}],
        "self_review": [{"focus":focus,"question":question,"answer":answer,"verdict":verdict,"revision":""}
            for focus,question,answer,verdict in [
                ("motivation","Does a character need a reason to move?","This graphic study presents a spatial change, not a character.","not_applicable"),
                ("stakes","Is jeopardy required to read the action?","The goal is to notice a change in shape rather than a dramatic consequence.","not_applicable"),
                ("causality","What makes the rim appear?","The slightly smaller dark disk occludes the fixed bright face.","pass"),
                ("clarity","Can viewers recognize the movement without labels?","Strong contrast separates the disks from the dark grid.","pass"),
                ("ending","Is the final arrangement readable?","Both disk centers remain aligned for the final hold.","pass"),
                ("filmability","Can the kit animate this cleanly?","A single shot-local horizontal track controls the moving disk.","pass")]]
    }
    ink, pale, amber = "#111D2B", "#E8E8DD", "#FFC060"
    nodes = [rect("top-rule",460,2,"#446071",x=40,y=72),
             text("category","FIELD NOTES   /   MOTION",40,48,17,"#8BCFC7",align="left"),
             text("index","01",500,48,17,pale,align="right"),
             text("title","Alignment",37,155,84,pale,font="display",align="left"),
             text("subtitle","Two disks, one center.",41,226,24,"#A4B7BD",align="left")]
    for i,x in enumerate(range(42,500,38)):
        nodes.append(rect(f"grid-x{i}",1,370,"#263847",x=x,y=318))
    for i,y in enumerate(range(318,690,37)):
        nodes.append(rect(f"grid-y{i}",456,1,"#263847",x=42,y=y))
    nodes += [ellipse("reference-ring",123,123,None,x=310,y=522,stroke="#46616A",stroke_width=2),
              ellipse("bright",106,106,amber,x=310,y=522),
              ellipse("moving",96,96,"#344757",x=track((0,120),(10,120),(48,310),(71,310)),y=522),
              text("rail-label","POSITION",40,771,16,"#8BCFC7",align="left"),
              text("rail-end","02  /  REGISTER",500,771,16,"#A4B7BD",align="right"),
              rect("rail",460,2,"#526A75",x=40,y=811),
              ellipse("cursor",6,6,amber,x=track((0,46),(10,46),(48,494),(71,494)),y=812),
              text("footer","GEOMETRY STUDIES     /     SERIES 01",40,904,16,"#768C98",align="left")]
    doc["shots"]=[shot("field",0,72,"Read the movement from offset to centered.",ink,*nodes)]
    doc["beats"]=[beat("offset","field",5,"The disks sit offset.",["align"],["bright","moving"]),
                  beat("crossing","field",30,"The slate disk covers the amber face.",["align"],["moving"]),
                  beat("ring","field",60,"Only the bright outer rim remains.",["align"],["bright","moving"])]
    return doc


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", help="Editable story JSON output")
    save(make_story(),parser.parse_args().destination)
