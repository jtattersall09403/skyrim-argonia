// nifposed: held worn models (a body, its clothes, its head), each vertex carried by its bones to a pose, joined into one
// still model over a held body's file, whose root, extra data and collision stay. Built as nifitem is (build.sh).
//   nifposed --bones <skeleton.nif>                    one JSON line a node: name, parent, its transform to the root
//   nifposed --hull <donor.nif>                        the names of the donor's collision blocks
//   nifposed <pose.txt> <donor.nif> <out.nif> <worn.nif>...   pose.txt: a line a bone, name TAB 12 numbers (rows of its
//                                                      transform to the root in the pose), or "texture", the map a model asks for and the one it gets; JSON of what was written
#include "NifFile.hpp"
#include "bhk.hpp"
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <unordered_map>
using namespace nifly;

static MatTransform global(NifFile& n, NiNode* node) {
	MatTransform x = node->GetTransformToParent();
	NiNode* root = n.GetRootNode();
	for (NiNode* p = n.GetParentNode(node); p && p != root; p = n.GetParentNode(p)) x = p->GetTransformToParent().ComposeTransforms(x);
	return x;
}

int main(int argc, char** argv) {
	if (argc == 3 && std::string(argv[1]) == "--bones") {
		NifFile n;
		if (n.Load(std::filesystem::path(argv[2])) != 0) { std::cerr << "no skeleton\n"; return 1; }
		for (NiNode* b : n.GetNodes()) {
			NiNode* p = n.GetParentNode(b);
			MatTransform g = b == n.GetRootNode() ? MatTransform() : global(n, b);
			std::cout << "{\"name\":\"" << b->name.get() << "\",\"parent\":\"" << (p ? p->name.get() : "") << "\",\"m\":[";
			for (int r = 0; r < 3; r++) for (int c = 0; c < 4; c++) std::cout << (r + c ? "," : "") << (c < 3 ? g.rotation[r][c] : g.translation[r]);
			std::cout << "]}\n";
		}
		return 0;
	}
	if (argc == 3 && std::string(argv[1]) == "--hull") {
		NifFile n;
		if (n.Load(std::filesystem::path(argv[2])) != 0) return 1;
		std::vector<NiObject*> t; n.GetTree(t);
		for (auto* o : t) if (std::string(o->GetBlockName()).rfind("bhk", 0) == 0) std::cout << o->GetBlockName() << "\n";
		return 0;
	}
	if (argc < 5) { std::cerr << "usage: nifposed <pose.txt> <donor.nif> <out.nif> <worn.nif>...\n"; return 2; }
	std::map<std::string, MatTransform> pose;
	std::map<std::string, std::string> skins;      // "texture TAB old TAB new": the race's skin for the body's stand-in map
	Vector3 shift;                                  // "collision TAB x y z": the donor's solid moved under the body
	auto low = [](std::string x) { for (auto& c : x) c = c == '/' ? '\\' : (char)tolower(c); return x; };
	std::ifstream f(argv[1]);
	for (std::string l; std::getline(f, l);) {
		size_t t = l.find('\t');
		if (t == std::string::npos) continue;
		if (l.rfind("texture\t", 0) == 0) { size_t u = l.find('\t', t + 1); skins[low(l.substr(t + 1, u - t - 1))] = l.substr(u + 1); continue; }
		std::istringstream s(l.substr(t + 1));
		if (l.rfind("collision\t", 0) == 0) { s >> shift.x >> shift.y >> shift.z; continue; }
		MatTransform m;
		for (int r = 0; r < 3; r++) for (int c = 0; c < 4; c++) { float v; s >> v; if (c < 3) m.rotation[r][c] = v; else m.translation[r] = v; }
		pose[l.substr(0, t)] = m;
	}
	NifFile out;
	if (out.Load(std::filesystem::path(argv[2])) != 0) { std::cerr << "no donor\n"; return 1; }
	for (auto* s : out.GetShapes()) out.DeleteShape(s);
	size_t shapes = 0, tris = 0;
	for (int a = 4; a < argc; a++) {
		NifFile in;
		if (in.Load(std::filesystem::path(argv[a])) != 0) { std::cerr << "cannot read " << argv[a] << "\n"; return 1; }
		for (auto* s : in.GetShapes()) {
			std::vector<Vector3> v;
			std::vector<Triangle> t;
			if ((s->flags & 1) || !in.GetVertsForShape(s, v) || v.empty() || !s->GetTriangles(t) || t.empty()) continue;
			if (!s->IsSkinned()) { std::cerr << argv[a] << ": " << s->name.get() << " hangs on no bone, left out\n"; continue; }
			std::vector<Vector3> nr, pv(v.size()), pn(v.size());
			const auto* n0 = in.GetNormalsForShape(s);
			if (n0 && n0->size() == v.size()) nr = *n0;
			const auto* uv = in.GetUvsForShape(s);
			std::vector<float> ws(v.size(), 0.f);
			std::vector<std::string> bones;
			in.GetShapeBoneList(s, bones);
			for (uint32_t b = 0; b < bones.size(); b++) {
				auto it = pose.find(bones[b]);
				MatTransform s2b;
				if (it == pose.end()) { std::cerr << argv[a] << ": the pose has no bone " << bones[b] << "\n"; continue; }
				if (!in.GetShapeTransformSkinToBone(s, b, s2b)) continue;
				MatTransform x = it->second.ComposeTransforms(s2b);
				std::unordered_map<uint16_t, float> w;
				in.GetShapeBoneWeights(s, b, w);
				for (auto& [i, k] : w) if (i < v.size() && k > 0) {
					pv[i] += x.ApplyTransform(v[i]) * k;
					if (!nr.empty()) pn[i] += (x.rotation * nr[i]) * k;
					ws[i] += k;
				}
			}
			for (size_t i = 0; i < v.size(); i++) if (ws[i] <= 0) { std::cerr << argv[a] << ": a vertex on no bone\n"; return 1; }
			for (size_t i = 0; i < v.size(); i++) { pv[i] = pv[i] / ws[i]; pn[i].Normalize(); }
			std::string name = "Body" + std::to_string(shapes);
			auto* o = out.CreateShapeFromData(name, &pv, &t, uv, nr.empty() ? nullptr : &pn);
			if (!o) { std::cerr << "cannot make " << name << "\n"; return 1; }
			for (int i = 0; i < 9; i++) { std::string x; in.GetTextureSlot(s, x, i); if (i > 1) x.clear(); if (auto k = skins.find(low(x)); k != skins.end()) x = k->second; out.SetTextureSlot(o, x, i); }
			auto* sh = dynamic_cast<BSLightingShaderProperty*>(out.GetShader(o));
			auto* ih = dynamic_cast<BSLightingShaderProperty*>(in.GetShader(s));
			if (sh && ih) {      // a still thing's plain shader: no skin tint, no model-space normals taken as tangent ones
				sh->bslspShaderType = 0;
				sh->shaderFlags2 |= ih->shaderFlags2 & SLSF2_DOUBLE_SIDED;
				sh->glossiness = ih->glossiness;
				sh->specularStrength = std::min(ih->specularStrength, 0.5f);
				if (ih->shaderFlags1 & SLSF1_MODEL_SPACE_NORMALS) { std::string flat = "textures\\default_n.dds"; out.SetTextureSlot(o, flat, 1); }
			}
			if (auto* al = in.GetAlphaProperty(s)) {
				auto p = std::make_unique<NiAlphaProperty>();
				p->flags = al->flags; p->threshold = al->threshold;
				out.AssignAlphaProperty(o, std::move(p));
			}
			if (nr.empty()) out.CalcNormalsForShape(o, true);
			out.CalcTangentsForShape(o);
			o->UpdateBounds();
			shapes++; tris += t.size();
		}
	}
	std::vector<NiObject*> tree;
	out.GetTree(tree);
	for (auto* o : tree)
		if (auto* b = dynamic_cast<bhkRigidBody*>(o); b && std::string(o->GetBlockName()) == "bhkRigidBodyT") {
			b->translation.x += shift.x / 69.99125f; b->translation.y += shift.y / 69.99125f; b->translation.z += shift.z / 69.99125f;
		}
	out.DeleteUnreferencedBlocks();
	if (out.Save(std::filesystem::path(argv[3])) != 0) { std::cerr << "cannot write\n"; return 1; }
	std::cout << "{\"shapes\":" << shapes << ",\"tris\":" << tris << "}" << std::endl;
	return 0;
}
