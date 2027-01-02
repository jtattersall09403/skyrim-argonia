// skinsize: the bounds of worn models as a race's skeleton carries them at rest, bones' scales counted.
//   skinsize <skeleton.nif or -> <worn.nif>...      JSON: {"lo":[x,y,z],"hi":[x,y,z],"scale":the largest bone's scale,"verts":n}; "-" keeps each model's own bones; stiff parts are counted too
//   skinsize --bones <skeleton.nif> <worn.nif>...   JSON: {"bone name":{"at":[x,y,z],"turn":[9],"scale":s,"flesh":[[x,y,z],...]}}: where each bone stands at rest and the points of the models that it carries more than any other bone does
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

static int fleshOf(int argc, char** argv) {
	NifFile k;
	if (argc < 4 || k.Load(std::filesystem::path(argv[2])) != 0) { std::cerr << "no skeleton\n"; return 1; }
	auto pose = bonesOf(k);
	std::unordered_map<std::string, std::vector<Vector3>> flesh;
	for (int a = 3; a < argc; a++) {
		NifFile in;
		if (in.Load(std::filesystem::path(argv[a])) != 0) { std::cerr << "cannot read " << argv[a] << "\n"; return 1; }
		auto own = bonesOf(in);
		for (auto* s : in.GetShapes()) {
			std::vector<Vector3> v;
			if ((s->flags & 1) || !in.GetVertsForShape(s, v) || !s->IsSkinned()) continue;
			std::vector<Vector3> at(v.size());
			std::vector<float> ws(v.size(), 0.f), most(v.size(), 0.f);
			std::vector<std::string> bones, whose(v.size());
			in.GetShapeBoneList(s, bones);
			for (uint32_t b = 0; b < bones.size(); b++) {
				auto it = pose.find(bones[b]);
				if (it == pose.end()) { it = own.find(bones[b]); if (it == own.end()) continue; }
				MatTransform s2b;
				if (!in.GetShapeTransformSkinToBone(s, b, s2b)) continue;
				MatTransform x = it->second.ComposeTransforms(s2b);
				std::unordered_map<uint16_t, float> w;
				in.GetShapeBoneWeights(s, b, w);
				for (auto& [i, q] : w) if (i < v.size() && q > 0) {
					at[i] += x.ApplyTransform(v[i]) * q; ws[i] += q;
					if (q > most[i]) { most[i] = q; whose[i] = bones[b]; }
				}
			}
			for (size_t i = 0; i < v.size(); i++) if (ws[i] > 0) flesh[whose[i]].push_back(at[i] / ws[i]);
		}
	}
	std::cout << "{";
	bool first = true;
	for (auto& [name, x] : pose) {
		std::cout << (first ? "" : ",") << "\"" << name << "\":{\"at\":[" << x.translation.x << "," << x.translation.y << "," << x.translation.z << "],\"turn\":[";
		for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) std::cout << (i + j ? "," : "") << x.rotation[i][j];
		std::cout << "],\"scale\":" << x.scale << ",\"flesh\":[";
		bool f = true;
		for (auto& p : flesh[name]) { std::cout << (f ? "" : ",") << "[" << p.x << "," << p.y << "," << p.z << "]"; f = false; }
		std::cout << "]}";
		first = false;
	}
	std::cout << "}\n";
	return 0;
}

int main(int argc, char** argv) {
	if (argc > 1 && std::string(argv[1]) == "--bones") return fleshOf(argc, argv);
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
