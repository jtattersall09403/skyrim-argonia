// nifdump: a NIF's drawable shapes as one flat binary the Python side turns into a GLB (tools/places/assets/nifglb.py).
// Built against ousnius/nifly (pinned in infra/build-vm/toolchain.lock) by tools/places/assets/nifdump/build.sh.
// Usage: nifdump <in.nif> <out.bin>, or nifdump --batch (stdin lines "in\tout"; one "ok" or "err <why>" per line).
// out.bin: u32 header length, the JSON header, then the arrays the header's offsets name (little-endian).
#include "NifFile.hpp"
#include <cstdio>
#include <fstream>
#include <cmath>
#include <iostream>
#include <sstream>
#include <string>
#include <unordered_map>

using namespace nifly;

static std::string esc(const std::string& s) {
	std::string o;
	for (unsigned char c : s) {
		if (c == '"' || c == '\\') { o += '\\'; o += (char)c; }
		else if (c < 0x20 || c > 0x7e) { char b[8]; snprintf(b, sizeof b, "\\u%04x", c); o += b; }
		else o += (char)c;
	}
	return o;
}

// a float as JSON can read it: a material's unset colour may hold NaN or inf bits (Beyond Skyrim's cyrbrumawallroof.nif)
static float num(float f) { return std::isfinite(f) ? f : 0.0f; }

static std::string dump(const std::string& in, const std::string& out) {
	NifFile nif;
	if (nif.Load(std::filesystem::path(in)) != 0) return "not a NIF nifly can read";
	std::ostringstream js;
	std::string blob;
	auto put = [&](const void* p, size_t n) { size_t at = blob.size(); blob.append((const char*)p, n); return at; };
	js << "{\"shapes\":[";
	bool first = true;
	for (NiShape* s : nif.GetShapes()) {
		std::vector<Vector3> v;
		std::vector<Triangle> t;
		if (!nif.GetVertsForShape(s, v) || v.empty()) continue;
		s->GetTriangles(t);
		if (t.empty()) continue;
		// the shape's transform to the root: its own, then every parent node's below the root. The root node's own
		// transform is never used: the game sets it to the reference's place and turn (ShipTrapdoor01's root turns a
		// quarter about x; its record's OBND and every Bethesda placement read it without that turn)
		NiNode* root = nif.GetRootNode();
		MatTransform rootInv = root ? root->GetTransformToParent().InverseTransform() : MatTransform();
		MatTransform x = s->GetTransformToParent();
		bool hidden = s->flags & 1;
		// moves: the shape hangs under a node a transform controller carries along a path (a rock's circling birds)
		// with no collision on the way up to that node, so it is not where it stands and nothing can bump into it; a
		// gear turning or a door swinging in place is not one
		auto moved = [&](NiAVObject* o) {
			auto* c = dynamic_cast<NiSingleInterpController*>(nif.GetHeader().GetBlock<NiTimeController>(o->controllerRef));
			if (!c || std::string(c->GetBlockName()).find("TransformController") == std::string::npos) return false;
			auto* i = nif.GetHeader().GetBlock<NiObject>(c->interpolatorRef.index);
			return i && std::string(i->GetBlockName()) == "NiPathInterpolator";
		};
		bool coll = !s->collisionRef.IsEmpty(), moves = !coll && moved(s);
		for (NiNode* p = nif.GetParentNode(s); p; p = nif.GetParentNode(p)) {
			if (p != root) x = p->GetTransformToParent().ComposeTransforms(x);
			if (p->flags & 1) hidden = true;
			if (!p->collisionRef.IsEmpty()) coll = true;
			if (!coll && moved(p)) moves = true;
		}
		// a skinned shape as the game rests it: each vertex carried by its bones (their rest nodes in this file, to the
		// root) through its skin-to-bone transforms, weighted; the shape's own transform is not used by the game then
		const auto* n0 = nif.GetNormalsForShape(s);
		std::vector<Vector3> nr;
		if (n0 && n0->size() == v.size()) nr = *n0;
		bool posed = false;
		if (s->IsSkinned()) {
			std::vector<std::string> bones;
			nif.GetShapeBoneList(s, bones);
			std::vector<Vector3> pv(v.size()), pn(v.size());
			std::vector<float> ws(v.size(), 0.0f);
			for (uint32_t b = 0; b < bones.size(); b++) {
				MatTransform s2b, b2g;
				if (!nif.GetShapeTransformSkinToBone(s, b, s2b) || !nif.GetNodeTransformToGlobal(bones[b], b2g)) continue;
				MatTransform t = rootInv.ComposeTransforms(b2g).ComposeTransforms(s2b);
				std::unordered_map<uint16_t, float> w;
				nif.GetShapeBoneWeights(s, b, w);
				for (auto& [i, wt] : w) {
					if (i >= v.size() || wt <= 0) continue;
					pv[i] += t.ApplyTransform(v[i]) * wt;
					if (!nr.empty()) pn[i] += (t.rotation * nr[i]) * wt;
					ws[i] += wt;
				}
			}
			size_t got = 0;
			for (auto w : ws) if (w > 0) got++;
			if (got == v.size()) {
				for (size_t i = 0; i < v.size(); i++) {
					v[i] = pv[i] / ws[i];
					if (!nr.empty()) { pn[i].Normalize(); nr[i] = pn[i]; }
				}
				posed = true;
				x = MatTransform();
			}
		}
		float m[12];
		for (int c = 0; c < 3; c++) {
			Vector3 e(c == 0, c == 1, c == 2);
			Vector3 col = x.rotation * e * x.scale;
			m[c] = col.x; m[4 + c] = col.y; m[8 + c] = col.z;
		}
		m[3] = x.translation.x; m[7] = x.translation.y; m[11] = x.translation.z;
		std::vector<float> pos; for (auto& p : v) { pos.push_back(p.x); pos.push_back(p.y); pos.push_back(p.z); }
		std::vector<uint32_t> idx; for (auto& tr : t) { idx.push_back(tr.p1); idx.push_back(tr.p2); idx.push_back(tr.p3); }
		size_t opos = put(pos.data(), pos.size() * 4), oidx = put(idx.data(), idx.size() * 4);
		long onrm = -1, ouv = -1, ocol = -1;
		if (!nr.empty()) { std::vector<float> a; for (auto& q : nr) { a.push_back(q.x); a.push_back(q.y); a.push_back(q.z); } onrm = put(a.data(), a.size() * 4); }
		const auto* uv = nif.GetUvsForShape(s);
		if (uv && uv->size() == v.size()) { std::vector<float> a; for (auto& q : *uv) { a.push_back(q.u); a.push_back(q.v); } ouv = put(a.data(), a.size() * 4); }
		const auto* cl = nif.GetColorsForShape(s);
		if (cl && cl->size() == v.size()) { std::vector<float> a; for (auto& q : *cl) { a.push_back(q.r); a.push_back(q.g); a.push_back(q.b); a.push_back(q.a); } ocol = put(a.data(), a.size() * 4); }
		NiShader* sh = nif.GetShader(s);
		std::string tex[2], glow;
		nif.GetTextureSlot(s, tex[0], 0);
		nif.GetTextureSlot(s, tex[1], 1);
		if (sh && sh->HasGlowmap()) nif.GetTextureSlot(s, glow, 2);
		NiAlphaProperty* al = nif.GetAlphaProperty(s);
		if (!first) js << ",";
		first = false;
		js << "{\"name\":\"" << esc(s->name.get()) << "\",\"block\":\"" << s->GetBlockName() << "\",\"verts\":" << v.size()
		   << ",\"tris\":" << t.size() << ",\"hidden\":" << (hidden ? "true" : "false")
		   << ",\"skinned\":" << (s->IsSkinned() ? "true" : "false") << ",\"posed\":" << (posed ? "true" : "false") << ",\"moves\":" << (moves ? "true" : "false") << ",\"m\":[";
		for (int i = 0; i < 12; i++) js << (i ? "," : "") << num(m[i]);
		js << "],\"pos\":" << opos << ",\"idx\":" << oidx << ",\"nrm\":" << onrm << ",\"uv\":" << ouv << ",\"col\":" << ocol
		   << ",\"tex\":[\"" << esc(tex[0]) << "\",\"" << esc(tex[1]) << "\"]";
		if (sh) {
			Vector2 uo = sh->GetUVOffset(), us = sh->GetUVScale();
			js << ",\"shader\":{\"type\":\"" << sh->GetBlockName() << "\",\"two_sided\":" << (sh->IsDoubleSided() ? "true" : "false")
			   << ",\"vertex_colors\":" << (sh->HasVertexColors() ? "true" : "false")
			   << ",\"vertex_alpha\":" << (sh->HasVertexAlpha() ? "true" : "false")
			   << ",\"flags2\":" << (dynamic_cast<BSShaderProperty*>(sh) ? dynamic_cast<BSShaderProperty*>(sh)->shaderFlags2 : 0)
			   << ",\"flags1\":" << (dynamic_cast<BSShaderProperty*>(sh) ? dynamic_cast<BSShaderProperty*>(sh)->shaderFlags1 : 0)
			   << ",\"shader_type\":" << sh->GetShaderType()
			   << ",\"emissive\":" << (sh->IsEmissive() ? "true" : "false")
			   << ",\"glow\":\"" << esc(glow) << "\""
			   << ",\"env\":" << (sh->HasEnvironmentMapping() ? "true" : "false")
			   << ",\"alpha_value\":" << num(sh->GetAlpha());
			Color4 ec = sh->GetEmissiveColor();
			js << ",\"emissive_color\":[" << num(ec.r) << "," << num(ec.g) << "," << num(ec.b) << "],\"emissive_mult\":" << num(sh->GetEmissiveMultiple())
			   << ",\"uv_offset\":[" << num(uo.u) << "," << num(uo.v) << "],\"uv_scale\":[" << num(us.u) << "," << num(us.v) << "]}";
		}
		if (al) js << ",\"alpha\":{\"flags\":" << al->flags << ",\"threshold\":" << (int)al->threshold << "}";
		js << "}";
	}
	js << "]}";
	std::string h = js.str();
	std::ofstream f(out, std::ios::binary);
	uint32_t hl = (uint32_t)h.size();
	f.write((const char*)&hl, 4);
	f.write(h.data(), h.size());
	f.write(blob.data(), blob.size());
	return f ? "" : "cannot write " + out;
}

int main(int argc, char** argv) {
	if (argc == 3) {
		std::string e;
		try { e = dump(argv[1], argv[2]); } catch (const std::exception& x) { e = std::string("exception: ") + x.what(); }
		if (!e.empty()) { std::cerr << e << "\n"; return 1; }
		return 0;
	}
	if (argc == 2 && std::string(argv[1]) == "--batch") {
		std::string line;
		while (std::getline(std::cin, line)) {
			auto tab = line.find('\t');
			std::string e = "bad line";
			if (tab != std::string::npos) {
				try { e = dump(line.substr(0, tab), line.substr(tab + 1)); } catch (const std::exception& x) { e = std::string("exception: ") + x.what(); } catch (...) { e = "exception"; }
			}
			std::cout << (e.empty() ? "ok" : "err " + e) << std::endl;
		}
		return 0;
	}
	std::cerr << "usage: nifdump <in.nif> <out.bin> | nifdump --batch\n";
	return 2;
}
