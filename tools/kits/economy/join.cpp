// SPDX-License-Identifier: GPL-3.0-or-later
// A built block of a kit as one drawn model, and each of its pieces as its collision alone. Link with nifly.
// Driven by nifs.py; every file is read back before it counts.
//   join  < stream: u32 models; each: text path, text name, u32 far, u32 groups; each group: text donor nif, u32 shape of
//          the donor whose shader, textures and alpha it takes, u32 vertices, u32 triangles, float3 positions, float2 UVs,
//          float3 normals, u16x3 triangles. Game units, the model's own frame.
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

static void join() {
	string path = text(), name = text(); bool far = num(); unsigned groups = num(), want = 0;
	NifFile f; f.Create(NiVersion::getSSE());
	auto root = make_unique<BSFadeNode>(); root->name.get() = name; f.GetHeader().ReplaceBlock(0, move(root));
	map<string, unique_ptr<NifFile>> donors;
	for (unsigned g = 0; g < groups; g++) {
		string from = text(); unsigned at = num(), nv = num(), nt = num();
		if (!nv || nv > 65535 || !nt || nt > 65535) throw runtime_error("shape size in "+name);
		auto pos = many<Vector3>(nv); auto uv = many<Vector2>(nv); auto nor = many<Vector3>(nv); auto tri = many<Triangle>(nt);
		auto& d = donors[from]; if (!d) { d = make_unique<NifFile>(); if (d->Load(filesystem::path(from))) throw runtime_error("load "+from); }
		auto shapes = d->GetShapes(); if (at >= shapes.size()) throw runtime_error("no shape in "+from);
		auto* s = dynamic_cast<BSTriShape*>(f.CloneShape(shapes[at], "part"+to_string(g), d.get())); if (!s) throw runtime_error("clone from "+from);
		s->SetTransformToParent(MatTransform()); s->Create(f.GetHeader().GetVersion(), &pos, &tri, &uv, &nor); f.CalcTangentsForShape(s);
		auto* sh = dynamic_cast<BSLightingShaderProperty*>(f.GetShader(s)); if (!sh) throw runtime_error("shader from "+from);
		sh->SetVertexColors(false); if (far) sh->shaderFlags1 = 0x80400300u;   // as Skyrim's own *_lod_*.nif
		want += nt;
	}
	if (f.Save(filesystem::path(path))) throw runtime_error("save "+path);
	NifFile c; if (c.Load(filesystem::path(path))) throw runtime_error("load "+path);
	auto got = c.GetShapes(); if (got.size() != groups) throw runtime_error("shapes "+path);
	for (auto* s : got) {
		vector<Triangle> t; s->GetTriangles(t); want -= t.size(); string tex; c.GetTextureSlot(s, tex, 0);
		if (!s->HasNormals() || !s->HasTangents() || tex.empty()) throw runtime_error("shape "+path);
	}
	if (want) throw runtime_error("triangles "+path);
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

int main(int argc, char** argv) {
	try { string how = argc > 1 ? argv[1] : ""; if (how != "join" && how != "solid") return 2;
		unsigned n = num(); for (unsigned i = 0; i < n; i++) how == "join" ? join() : solid(); return 0;
	} catch (const exception& e) { cerr << e.what() << "\n"; return 1; }
}
