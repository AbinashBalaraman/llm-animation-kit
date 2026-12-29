"""Native aspect ratio must agree from authoring through visual evidence and encoding."""
import unittest
from tempfile import TemporaryDirectory
from PIL import Image
from animation_kit.formats import ARTBOARDS
from animation_kit.contracts import validate
from animation_kit.authoring import ellipse
from animation_kit.story import draw_frame, evaluate, visible_evidence
from animation_kit.render import render
from animation_kit.tools import Tools
from test_story import tiny_story


class FormatTests(unittest.TestCase):
    def test_discovery_describes_native_formats_and_default_profiles(self):
        with TemporaryDirectory() as folder:
            caps=Tools(folder).discover_capabilities()
            self.assertEqual(caps["default_format"],"landscape")
            self.assertEqual(caps["profiles"],{"preview":list(ARTBOARDS["landscape"].preview),"final":list(ARTBOARDS["landscape"].final)})
            self.assertIn("formats[scene.format]",caps["profiles_note"])
            descriptions={t["name"]:t["description"] for t in caps["tools"]}
            for tool,profile in (("preview","preview"),("render_final","final")):
                self.assertIn("portrait",descriptions[tool])
                self.assertIn("square",descriptions[tool])
                self.assertIn("formats[scene.format]."+profile,descriptions[tool])
            for name,board in ARTBOARDS.items():
                self.assertEqual(caps["formats"][name]["preview"],list(board.preview))
                self.assertEqual(caps["formats"][name]["final"],list(board.final))

    def test_implicit_and_explicit_landscape_match(self):
        s=tiny_story()
        self.assertNotIn("format",s)
        a,ta=draw_frame(s,3)
        s["format"]="landscape"
        b,tb=draw_frame(s,3)
        self.assertEqual(a.tobytes(),b.tobytes())
        self.assertEqual(ta,tb)

    def test_bad_preset_and_stretched_requests_rejected(self):
        s=tiny_story(); s["format"]="16x2"
        self.assertFalse(validate(s)["valid"])
        s["format"]="portrait"
        with self.assertRaises(ValueError): draw_frame(s,0,640,360)

    def test_visibility_uses_native_canvas_and_camera(self):
        s=tiny_story()
        s["shots"][0]["nodes"]=[ellipse("low",20,20,"#FFCC44",x=270,y=860),
                                ellipse("right",20,20,"#CC44FF",x=850,y=270)]
        for name,expected in [("portrait",(True,False)),("landscape",(False,True)),("square",(False,False))]:
            with self.subTest(name=name):
                s["format"]=name
                state=evaluate(s,0)
                self.assertEqual(tuple(visible_evidence(state,key) for key in ("low","right")),expected)
        s["format"]="portrait"
        s["shots"][0]["camera"]={"x":850,"y":270,"zoom":1}
        im,_=draw_frame(s,0)
        self.assertEqual(im.getpixel((180,320)),(204,68,255))
        self.assertEqual(im.getpixel((0,0)),(18,35,52))

    def test_native_strips_contact_sheets_and_decoded_exports(self):
        for name in ("portrait","square"):
            with self.subTest(name=name), TemporaryDirectory() as folder:
                board=ARTBOARDS[name]
                s=tiny_story(); s["format"]=name
                api=Tools(folder); api.create_project("sample",s)
                result=api.preview_motion("sample",0,11,step=6)
                with Image.open(result["image_path"]) as sheet:
                    w,h=board.storyboard
                    self.assertEqual(sheet.size,(3*w,h+25))
                for profile in ("preview","final"):
                    manifest=render(api.store,"sample",profile)
                    self.assertEqual(manifest["decoded_frame_count"],12)
                    self.assertEqual((manifest["width"],manifest["height"]),getattr(board,profile))
                    with Image.open(manifest["contact_sheet_path"]) as contact:
                        w,h=board.contact
                        self.assertEqual(contact.width,4*w)
                        self.assertEqual(contact.height%(h+24),0)


if __name__=="__main__": unittest.main()
