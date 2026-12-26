// SPDX-License-Identifier: GPL-3.0-or-later
// A built block of a kit as one drawn model, and each of its pieces as its collision alone. Link with nifly.
// Driven by nifs.py; every file is read back before it counts.
//   join  < stream: u32 models; each: text path, text name, u32 far, u32 groups; each group: text donor nif, u32 shape of
//          the donor whose shader, textures and alpha it takes, u32 vertices, u32 triangles, u32 whether its corners carry colours,
//          float3 positions, float2 UVs, float3 normals, u16x3 triangles, float4 colours. Game units, its own frame.
//   floor < stream: u32 models; each: text nif (changed in place), u32 material, u32 hulls; each hull: u32 corners, u32
//          planes, float4 corners, float4 planes (outward, Havok metres). The model must have no collision yet.
//   lean  < stream: u32 models; each: text nif (changed in place), u32 shapes; each: u32 shape, u32 vertices, u32 triangles, u32 coloured,
//          float3 positions in the shape's own frame, float2 UVs, float3 normals, u16x3 triangles, float4 colours. All else stays as it was.
//   solid < stream: u32 models; each: text source nif, text path.
// A piece left as collision is made as Skyrim makes its own unseen collision (meshes/markers/misc/
// invisiblecollision01.nif): BSXFlags 162 and one shape by the name EditorMarker with an effect shader.
#include "NifFile.hpp"
#include "ExtraData.hpp"
#include "bhk.hpp"
#include <iostream>
#include <map>
using namespace nifly;
using namespace std;
static void raw(void* p, size_t n) { if (n && !cin.read((char*)p, n)) throw runtime_error("short stream"); }
static unsigned num() { unsigned v; raw(&v, 4); return v; }
template<typename T> static vector<T> many(size_t n) { vector<T> v(n); raw(v.data(), sizeof(T)*n); return v; }
static string text() { auto v = many<char>(num()); return string(v.begin(), v.end()); }
static unsigned solids(NifFile& f) {
	auto& h = f.GetHeader(); unsigned n = 0;
	for (unsigned b = 0; b < h.GetNumBlocks(); b++) if (h.GetBlock<bhkShape>(b)) n++;
	return n;
}

static void flag(NifFile& f, unsigned bits) {
	bool set = false; auto& h = f.GetHeader();
	for (unsigned b = 0; b < h.GetNumBlocks(); b++) if (auto* x = h.GetBlock<BSXFlags>(b)) { x->integerData |= bits; set = true; }
	if (!set) { auto x = make_unique<BSXFlags>(); x->name.get() = "BSX"; x->integerData = bits; f.AssignExtraData(f.GetRootNode(), move(x)); }
}

static void join() {
	string path = text(), name = text(); bool far = num(); unsigned groups = num(), want = 0;
	NifFile f; f.Create(NiVersion::getSSE());
	auto root = make_unique<BSFadeNode>(); root->name.get() = name; f.GetHeader().ReplaceBlock(0, move(root));
	map<string, unique_ptr<NifFile>> donors; bool night = false;
	for (unsigned g = 0; g < groups; g++) {
		string from = text(); unsigned at = num(), nv = num(), nt = num(), shaded = num();
		if (!nv || nv > 65535 || !nt || nt > 65535) throw runtime_error("shape size in "+name);
		auto pos = many<Vector3>(nv); auto uv = many<Vector2>(nv); auto nor = many<Vector3>(nv); auto tri = many<Triangle>(nt); auto col = many<Color4>(shaded ? nv : 0);
		auto& d = donors[from]; if (!d) { d = make_unique<NifFile>(); if (d->Load(filesystem::path(from))) throw runtime_error("load "+from); }
		auto shapes = d->GetShapes(); if (at >= shapes.size()) throw runtime_error("no shape in "+from);
		auto* s = dynamic_cast<BSTriShape*>(f.CloneShape(shapes[at], "part"+to_string(g), d.get())); if (!s) throw runtime_error("clone from "+from);
		s->SetTransformToParent(MatTransform()); s->Create(f.GetHeader().GetVersion(), &pos, &tri, &uv, &nor); f.CalcTangentsForShape(s);
		auto* sh = dynamic_cast<BSLightingShaderProperty*>(f.GetShader(s)); if (!sh) throw runtime_error("shader from "+from);
		sh->SetVertexColors(shaded); if (shaded) f.SetColorsForShape(s, col); if (far) sh->shaderFlags1 = 0x80400300u;   // as Skyrim's own *_lod_*.nif
		sh->shaderFlags2 &= ~(1u << 29);       // a joined plant stands still: the wind's sway is worked out about the plant's own root
		night |= bool(sh->shaderFlags1 & SLSF1_EXTERNAL_EMITTANCE);
		want += nt;
	}
	if (night) flag(f, 512);               // glass lit by the reference's emittance, as on SHouseForSale
	if (f.Save(filesystem::path(path))) throw runtime_error("save "+path);
	NifFile c; if (c.Load(filesystem::path(path))) throw runtime_error("load "+path);
	auto got = c.GetShapes(); if (got.size() != groups) throw runtime_error("shapes "+path);
	for (auto* s : got) {
		vector<Triangle> t; s->GetTriangles(t); want -= t.size(); string tex; c.GetTextureSlot(s, tex, 0);
		if (!s->HasNormals() || !s->HasTangents() || tex.empty()) throw runtime_error("shape "+path);
	}
	if (want) throw runtime_error("triangles "+path);
}

static void lean() {
	string path = text(); unsigned n = num(); NifFile f; if (f.Load(filesystem::path(path))) throw runtime_error("load "+path);
	unsigned had = solids(f); auto shapes = f.GetShapes(); vector<unsigned> want; for (auto* s : shapes) want.push_back(s->GetNumTriangles());
	for (unsigned i = 0; i < n; i++) {
		unsigned at = num(), nv = num(), nt = num(), shaded = num(); if (at >= shapes.size() || !nv || nv > 65535 || !nt || nt > 65535) throw runtime_error("shape "+path);
		auto pos = many<Vector3>(nv); auto uv = many<Vector2>(nv); auto nor = many<Vector3>(nv); auto tri = many<Triangle>(nt); auto col = many<Color4>(shaded ? nv : 0);
		auto* s = dynamic_cast<BSTriShape*>(shapes[at]); if (!s || s->IsSkinned()) throw runtime_error("not a plain shape "+path);
		s->Create(f.GetHeader().GetVersion(), &pos, &tri, &uv, &nor); f.CalcTangentsForShape(s); if (shaded) f.SetColorsForShape(s, col); want[at] = nt;
	}
	string next = path + ".new"; if (f.Save(filesystem::path(next))) throw runtime_error("save "+path);
	NifFile c; if (c.Load(filesystem::path(next)) || solids(c) != had) throw runtime_error("collision lost "+path);
	auto got = c.GetShapes(); if (got.size() != want.size()) throw runtime_error("shapes "+path);
	for (unsigned i = 0; i < want.size(); i++) if (got[i]->GetNumTriangles() != want[i]) throw runtime_error("triangles "+path);
	filesystem::rename(next, path);
}

static void solid() {
	string from = text(), path = text(); NifFile f; if (f.Load(filesystem::path(from))) throw runtime_error("load "+from);
	unsigned had = solids(f); auto& h = f.GetHeader();
	for (auto* s : f.GetShapes()) f.DeleteShape(s);
	vector<Vector3> pos{{0, 0, 0}, {1, 0, 0}, {0, 1, 0}}, nor(3, Vector3(0, 0, 1)); vector<Vector2> uv{{0, 0}, {1, 0}, {0, 1}}; vector<Triangle> tri{{0, 1, 2}};
	auto* s = f.CreateShapeFromData("EditorMarker", &pos, &tri, &uv, &nor); if (!s) throw runtime_error("marker "+path);
	auto fx = make_unique<BSEffectShaderProperty>(); unsigned at = h.AddBlock(move(fx)), old = s->ShaderPropertyRef()->index;
	s->ShaderPropertyRef()->index = at; h.DeleteBlock(old);
	bool set = false;
	for (unsigned b = 0; b < h.GetNumBlocks(); b++) if (auto* x = h.GetBlock<BSXFlags>(b)) { x->integerData = 162; set = true; }
	if (!set) { auto x = make_unique<BSXFlags>(); x->name.get() = "BSX"; x->integerData = 162; f.AssignExtraData(f.GetRootNode(), move(x)); }
	f.DeleteUnreferencedBlocks();
	if (f.Save(filesystem::path(path))) throw runtime_error("save "+path);
	NifFile c; if (c.Load(filesystem::path(path)) || c.GetShapes().size() != 1 || solids(c) != had) throw runtime_error("collision lost "+path);
}

static void floored() {
	string path = text(); unsigned mat = num(), n = num(); NifFile f; if (f.Load(filesystem::path(path))) throw runtime_error("load "+path);
	if (solids(f)) throw runtime_error("has collision already "+path);
	auto& h = f.GetHeader(); auto list = make_unique<bhkListShape>();
	for (unsigned i = 0; i < n; i++) {
		unsigned nv = num(), np = num(); auto P = many<Vector4>(nv), N = many<Vector4>(np); auto x = make_unique<bhkConvexVerticesShape>(); x->SetMaterial(mat); x->radius = .006f;
		for (auto& p : P) x->verts.push_back(p);
		for (auto& p : N) x->normals.push_back(p);
		list->subShapeRefs.AddBlockRef(h.AddBlock(move(x))); HavokFilter filter; list->filters.push_back(filter);
	}
	list->SetMaterial(mat);
	auto body = make_unique<bhkRigidBody>(); body->shapeRef.index = h.AddBlock(move(list)); body->mass = 0; body->broadPhaseType = 1; body->motionSystem = 7; body->qualityType = 1; body->restitution = .05f; body->friction = .64f;
	auto link = make_unique<bhkCollisionObject>(); link->bodyRef.index = h.AddBlock(move(body)); link->targetRef.index = 0; f.GetRootNode()->collisionRef.index = h.AddBlock(move(link));
	flag(f, 2);
	string next = path + ".new"; unsigned shapes = f.GetShapes().size(); if (f.Save(filesystem::path(next))) throw runtime_error("save "+path);
	NifFile c; if (c.Load(filesystem::path(next)) || c.GetShapes().size() != shapes || solids(c) != n + 1) throw runtime_error("collision lost "+path);
	filesystem::rename(next, path);
}

// Glass that shines by itself: the glow shader. A lantern's wears its own picture as the glow map and the candle lantern's
// colour, always. A window's wears <glass>_g and takes its strength from the emittance its reference gives, as SHouseForSale's.
// A window that glows already (a light kit's) keeps its picture, colour and strength, and gains the hour. Glass is known by its
// texture's name or, where a lamp and a window share a sheet, by its shape's.
static bool glass_of(NifFile& m, NiShape* s, const string& glass) {
	auto low = [](string t) { for (auto& c : t) c = tolower(c); return t; };
	string t, n = low(s->name.get()); m.GetTextureSlot(s, t, 0); return low(t).find("\\"+glass+".dds") != string::npos || n == glass || n.rfind(glass+"_", 0) == 0;
}
// night < stream as glow's; writes a line a model: 0 no such glass, 1 it is dark or glows at every hour, 2 it takes the hour
static void night() {
	string path = text(), glass = text(); num(); NifFile f; if (f.Load(filesystem::path(path))) throw runtime_error("load "+path); int got = 0;
	for (auto* s : f.GetShapes()) if (glass_of(f, s, glass)) {
		auto* sh = dynamic_cast<BSLightingShaderProperty*>(f.GetShader(s)); bool on = sh && sh->bslspShaderType == 2 && (sh->shaderFlags1 & SLSF1_EXTERNAL_EMITTANCE);
		got = !on ? 1 : got ? got : 2;
	}
	cout << got << "\n";
}
static void glow() {
	string path = text(), glass = text(); bool window = num(); float times = 2.f; NifFile f; if (f.Load(filesystem::path(path))) throw runtime_error("load "+path);
	auto ours = [&](NifFile& m, NiShape* s) { return glass_of(m, s, glass); };
	unsigned lit = 0;
	for (auto* s : f.GetShapes()) {
		if (!ours(f, s)) continue;
		auto* sh = dynamic_cast<BSLightingShaderProperty*>(f.GetShader(s)); if (!sh) throw runtime_error("shader "+path);
		string was; f.GetTextureSlot(s, was, 2); bool has = window && sh->bslspShaderType == 2 && !was.empty();
		sh->SetShaderType(2); sh->shaderFlags1 |= SLSF1_OWN_EMIT | (window ? SLSF1_EXTERNAL_EMITTANCE : 0u); sh->shaderFlags2 |= SLSF2_GLOW_MAP; lit++;
		if (has) continue;
		sh->SetEmissiveColor(window ? Color4(.898f, .898f, .898f, 1.f) : Color4(1.f, .804f, .463f, 1.f)); sh->SetEmissiveMultiple(times);
		string t; f.GetTextureSlot(s, t, 0); if (window) t = t.substr(0, t.size() - 4) + "_g.dds"; f.SetTextureSlot(s, t, 2);
	}
	if (window) flag(f, 512);
	if (!lit) throw runtime_error("no "+glass+" in "+path);
	string next = path + ".new"; unsigned had = solids(f), shapes = f.GetShapes().size(); if (f.Save(filesystem::path(next))) throw runtime_error("save "+path);
	NifFile c; if (c.Load(filesystem::path(next)) || c.GetShapes().size() != shapes || solids(c) != had) throw runtime_error("lost "+path);
	for (auto* s : c.GetShapes()) if (ours(c, s)) {
		auto* sh = dynamic_cast<BSLightingShaderProperty*>(c.GetShader(s)); string t; c.GetTextureSlot(s, t, 2);
		if (!sh || sh->bslspShaderType != 2 || t.empty() || (!window && sh->GetEmissiveMultiple() != times) || window != bool(sh->shaderFlags1 & SLSF1_EXTERNAL_EMITTANCE)) throw runtime_error("glow not kept "+path);
	}
	filesystem::rename(next, path);
}

int main(int argc, char** argv) {
	try { string how = argc > 1 ? argv[1] : ""; if (how != "join" && how != "solid" && how != "floor" && how != "lean" && how != "glow" && how != "night") return 2;
		unsigned n = num(); for (unsigned i = 0; i < n; i++) how == "join" ? join() : how == "solid" ? solid() : how == "lean" ? lean() : how == "glow" ? glow() : how == "night" ? night() : floored(); return 0;
	} catch (const exception& e) { cerr << e.what() << "\n"; return 1; }
}
