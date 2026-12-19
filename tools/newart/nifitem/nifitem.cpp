// nifitem: a made model put into a copy of a held item's model (the template swap of
// docs/research/new-art/skyrim-asset-pipeline.md): every node, extra data (BSXFlags, BSInvMarker) and the rigid body of
// the donor are kept; the geometry of its first shapes is replaced by ours, each shape keeping its node, shader, alpha
// and maps (or taking another model's shader), with our own colour and normal maps where given; the donor's shapes past
// ours are removed; its convex collision is replaced by the hull of our shape. Built against ousnius/nifly as niflod is (build.sh).
//   nifitem --hull <donor.nif>                  one JSON line: the donor's convex collision vertices and planes
//   nifitem <donor.nif> <item.bin> <out.nif> [<shader.nif>]   the item model; one JSON line of what was written; the
//                                               shader (type, flags, maps) from <shader.nif>'s first shape when given
// item.bin (little-endian): niflod's shapes file ("NLOD", ...; flags 1 normals, 2 colours), then "HULL", u32 vertices,
// f32 [4n] (Havok space, w 0), u32 planes, f32 [4m] (normal, w the plane's offset), or "NONE" to keep the donor's.
#include "NifFile.hpp"
#include "bhk.hpp"
#include <cstring>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>

using namespace nifly;

template <class T> static bool rd(std::istream& f, T* p, size_t n) { return (bool)f.read((char*)p, sizeof(T) * n); }

static bhkConvexVerticesShape* hullOf(NifFile& nif) {
	std::vector<NiObject*> tree;
	nif.GetTree(tree);
	for (auto* o : tree)
		if (auto* h = dynamic_cast<bhkConvexVerticesShape*>(o)) return h;
	return nullptr;
}

static int hull(const std::string& in) {
	NifFile nif;
	if (nif.Load(std::filesystem::path(in)) != 0) { std::cerr << "not a NIF nifly can read\n"; return 1; }
	auto* h = hullOf(nif);
	if (!h) { std::cout << "{\"hull\":null}" << std::endl; return 0; }
	std::ostringstream js;
	js << "{\"verts\":[";
	for (size_t i = 0; i < h->verts.size(); i++) { auto& v = h->verts[i]; js << (i ? "," : "") << "[" << v.x << "," << v.y << "," << v.z << "," << v.w << "]"; }
	js << "],\"planes\":[";
	for (size_t i = 0; i < h->normals.size(); i++) { auto& v = h->normals[i]; js << (i ? "," : "") << "[" << v.x << "," << v.y << "," << v.z << "," << v.w << "]"; }
	js << "]}";
	std::cout << js.str() << std::endl;
	return 0;
}

static int make(const std::string& donor, const std::string& in, const std::string& out, const std::string& shaderFrom) {
	NifFile nif;
	if (nif.Load(std::filesystem::path(donor)) != 0) { std::cerr << "donor: not a NIF nifly can read\n"; return 1; }
	auto shapes = nif.GetShapes();
	if (shapes.empty()) { std::cerr << "donor has no shape\n"; return 1; }
	// the shader to give every shape, when another model's is asked for (its first shape's)
	NifFile other;
	BSLightingShaderProperty* osh = nullptr;
	std::string oslot[9];
	if (!shaderFrom.empty()) {
		if (other.Load(std::filesystem::path(shaderFrom)) != 0 || other.GetShapes().empty()) { std::cerr << "shader model: no shape nifly can read\n"; return 1; }
		osh = dynamic_cast<BSLightingShaderProperty*>(other.GetShader(other.GetShapes()[0]));
		if (!osh) { std::cerr << "shader model: no lighting shader\n"; return 1; }
		for (int i = 0; i < 9; i++) other.GetTextureSlot(other.GetShapes()[0], oslot[i], i);
	}

	std::ifstream f(in, std::ios::binary);
	char magic[4];
	uint32_t count = 0;
	if (!rd(f, magic, 4) || memcmp(magic, "NLOD", 4) != 0 || !rd(f, &count, 1) || !count) { std::cerr << "not an item file\n"; return 1; }
	if (count > shapes.size()) { std::cerr << "more shapes (" << count << ") than the donor has (" << shapes.size() << ")\n"; return 1; }
	size_t wrote = 0;
	for (uint32_t k = 0; k < count; k++) {
		uint32_t nv, nt, flags;
		std::string tex[2];
		if (!rd(f, &nv, 1) || !rd(f, &nt, 1) || !rd(f, &flags, 1)) { std::cerr << "short item file\n"; return 1; }
		for (auto& t : tex) { uint16_t n; if (!rd(f, &n, 1)) return 1; t.resize(n); if (n && !rd(f, t.data(), n)) return 1; }
		if (!nv || !nt || nv > 65535) { std::cerr << "a shape with " << nv << " vertices, " << nt << " triangles\n"; return 1; }
		std::vector<Vector3> v(nv), nr;
		std::vector<Vector2> uv(nv);
		std::vector<Color4> col;
		std::vector<uint16_t> idx(nt * 3);
		bool ok = rd(f, &v[0], nv) && rd(f, &uv[0], nv);
		if (ok && (flags & 1)) { nr.resize(nv); ok = rd(f, &nr[0], nv); }
		if (ok && (flags & 2)) { col.resize(nv); ok = rd(f, &col[0], nv); }
		ok = ok && rd(f, &idx[0], nt * 3);
		if (!ok) { std::cerr << "short item file\n"; return 1; }
		std::vector<Triangle> tris;
		for (uint32_t i = 0; i < nt; i++) {
			if (idx[i * 3] >= nv || idx[i * 3 + 1] >= nv || idx[i * 3 + 2] >= nv) { std::cerr << "an index past the vertices\n"; return 1; }
			tris.emplace_back(idx[i * 3], idx[i * 3 + 1], idx[i * 3 + 2]);
		}
		// the donor's k-th shape keeps its node, transform, shader, alpha and place in the tree; only its geometry is ours
		auto* s = dynamic_cast<BSTriShape*>(shapes[k]);
		if (!s) { std::cerr << "donor shape " << k << " is not a BSTriShape\n"; return 1; }
		s->Create(nif.GetHeader().GetVersion(), &v, &tris, &uv, nr.empty() ? nullptr : &nr);
		if (nr.empty()) nif.CalcNormalsForShape(s, true);
		nif.CalcTangentsForShape(s);
		if (!col.empty()) { s->SetVertexColors(true); nif.SetColorsForShape(s, col); }
		else s->SetVertexColors(false);
		auto* sh = dynamic_cast<BSLightingShaderProperty*>(nif.GetShader(s));
		if (!sh) { std::cerr << "donor shape " << k << " has no lighting shader\n"; return 1; }
		if (osh) {
			sh->bslspShaderType = osh->bslspShaderType;
			sh->shaderFlags1 = osh->shaderFlags1;
			sh->shaderFlags2 = osh->shaderFlags2;
			sh->glossiness = osh->glossiness;
			sh->specularStrength = osh->specularStrength;
			sh->specularColor = osh->specularColor;
			sh->environmentMapScale = osh->environmentMapScale;
			for (int i = 0; i < 9; i++) nif.SetTextureSlot(s, oslot[i], i);
		}
		sh->shaderFlags2 = col.empty() ? (sh->shaderFlags2 & ~SLSF2_VERTEX_COLORS) : (sh->shaderFlags2 | SLSF2_VERTEX_COLORS);
		if (!tex[0].empty()) nif.SetTextureSlot(s, tex[0], 0);
		if (!tex[1].empty()) nif.SetTextureSlot(s, tex[1], 1);
		s->UpdateBounds();
		wrote += nt;
	}
	for (size_t k = count; k < shapes.size(); k++) nif.DeleteShape(shapes[k]);
	char tag[4];
	if (!rd(f, tag, 4)) { std::cerr << "no HULL or NONE section\n"; return 1; }
	size_t hv = 0;
	if (memcmp(tag, "HULL", 4) == 0) {
		auto* h = hullOf(nif);
		if (!h) { std::cerr << "donor has no convex collision to replace\n"; return 1; }
		uint32_t n, m;
		if (!rd(f, &n, 1) || !n) return 1;
		std::vector<Vector4> vv(n);
		if (!rd(f, &vv[0], n) || !rd(f, &m, 1) || !m) { std::cerr << "short hull\n"; return 1; }
		std::vector<Vector4> pp(m);
		if (!rd(f, &pp[0], m)) { std::cerr << "short hull\n"; return 1; }
		h->verts.clear();
		for (auto& x : vv) h->verts.push_back(x);
		h->normals.clear();
		for (auto& x : pp) h->normals.push_back(x);
		hv = n;
	} else if (memcmp(tag, "NONE", 4) != 0) { std::cerr << "unknown section after the shapes\n"; return 1; }
	if (nif.Save(std::filesystem::path(out)) != 0) { std::cerr << "cannot write " << out << "\n"; return 1; }
	std::cout << "{\"shapes\":" << count << ",\"tris\":" << wrote << ",\"hull_verts\":" << hv << "}" << std::endl;
	return 0;
}

int main(int argc, char** argv) {
	try {
		if (argc == 3 && std::string(argv[1]) == "--hull") return hull(argv[2]);
		if (argc == 4 || argc == 5) return make(argv[1], argv[2], argv[3], argc == 5 ? argv[4] : "");
	} catch (const std::exception& x) { std::cerr << "exception: " << x.what() << "\n"; return 1; }
	std::cerr << "usage: nifitem --hull <donor.nif> | nifitem <donor.nif> <item.bin> <out.nif> [<shader.nif>]\n";
	return 2;
}
