// skinsize: the bounds of worn models as a race's skeleton carries them at rest, bones' scales counted.
//   skinsize <skeleton.nif or -> <worn.nif>...      JSON: {"lo":[x,y,z],"hi":[x,y,z],"scale":the largest bone's scale,"verts":n}; "-" keeps each model's own bones; stiff parts are counted too
#include "NifFile.hpp"
#include <algorithm>
#include <iostream>
#include <unordered_map>
using namespace nifly;

static std::unordered_map<std::string, MatTransform> bonesOf(NifFile& n) {
	std::unordered_map<std::string, MatTransform> out;
	for (NiNode* b : n.GetNodes()) {
		MatTransform x = b->GetTransformToParent();
		if (b == n.GetRootNode()) x = MatTransform();
		else for (NiNode* p = n.GetParentNode(b); p && p != n.GetRootNode(); p = n.GetParentNode(p)) x = p->GetTransformToParent().ComposeTransforms(x);
		out[b->name.get()] = x;
	}
	return out;
}

int main(int argc, char** argv) {
	if (argc < 3) { std::cerr << "usage: skinsize <skeleton.nif or -> <worn.nif>...\n"; return 2; }
	std::unordered_map<std::string, MatTransform> pose;
	if (std::string(argv[1]) != "-") {
		NifFile k;
		if (k.Load(std::filesystem::path(argv[1])) != 0) { std::cerr << "no skeleton\n"; return 1; }
		pose = bonesOf(k);
	}
	float lo[3] = {1e9f, 1e9f, 1e9f}, hi[3] = {-1e9f, -1e9f, -1e9f}, most = 0;
	size_t count = 0;
	auto take = [&](const Vector3& p) {
		for (int c = 0; c < 3; c++) { lo[c] = std::min(lo[c], p[c]); hi[c] = std::max(hi[c], p[c]); }
		count++;
	};
	for (int a = std::string(argv[1]) == "-" ? 2 : 1; a < argc; a++) {
		NifFile in;
		if (in.Load(std::filesystem::path(argv[a])) != 0) { std::cerr << "cannot read " << argv[a] << "\n"; continue; }
		auto own = bonesOf(in);
		for (auto* s : in.GetShapes()) {
			std::vector<Vector3> v;
			if ((s->flags & 1) || !in.GetVertsForShape(s, v)) continue;
			if (!s->IsSkinned()) {      // a stiff part hangs whole on its own node, some machines' in the skeleton's own file
				MatTransform x = s->GetTransformToParent();
				NiNode* up = in.GetParentNode(s);
				if (up && up != in.GetRootNode()) { auto it = pose.find(up->name.get()); x = (it == pose.end() ? own[up->name.get()] : it->second).ComposeTransforms(x); }
				for (auto& p : v) take(x.ApplyTransform(p));
				continue;
			}
			std::vector<Vector3> at(v.size());
			std::vector<float> ws(v.size(), 0.f);
			std::vector<std::string> bones;
			in.GetShapeBoneList(s, bones);
			for (uint32_t b = 0; b < bones.size(); b++) {
				auto it = pose.find(bones[b]);
				if (it == pose.end()) { it = own.find(bones[b]); if (it == own.end()) continue; }
				MatTransform s2b;
				if (!in.GetShapeTransformSkinToBone(s, b, s2b)) continue;
				MatTransform x = it->second.ComposeTransforms(s2b);
				most = std::max(most, it->second.scale);
				std::unordered_map<uint16_t, float> w;
				in.GetShapeBoneWeights(s, b, w);
				for (auto& [i, k] : w) if (i < v.size() && k > 0) { at[i] += x.ApplyTransform(v[i]) * k; ws[i] += k; }
			}
			for (size_t i = 0; i < v.size(); i++) if (ws[i] > 0) {
				take(at[i] / ws[i]);
			}
		}
	}
	if (!count) { std::cerr << "no shape\n"; return 1; }
	std::cout << "{\"lo\":[" << lo[0] << "," << lo[1] << "," << lo[2] << "],\"hi\":[" << hi[0] << "," << hi[1] << "," << hi[2] << "],\"scale\":" << (most > 0 ? most : 1) << ",\"verts\":" << count << "}\n";
	return 0;
}
