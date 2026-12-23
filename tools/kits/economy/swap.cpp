// SPDX-License-Identifier: GPL-3.0-or-later
// Replace the drawn geometry of an exported static and leave the rest of the file as it is: collision, extra data and
// each kept shape's shader and textures. Link with nifly.   swap <in.nif> <out.nif> < stream
// stream: u32 shapes; each: u32 index of the shape of <in.nif> it takes the place of, u32 vertices, u32 triangles,
// u32 has colour, then float3 positions, float2 UVs, float3 normals, [u8x3 colour], u16x3 triangles.
// Every shape of <in.nif> the stream does not name is deleted.
#include "NifFile.hpp"
#include <iostream>
#include <map>
using namespace nifly;
using namespace std;
template<typename T> vector<T> read(size_t n){
 vector<T> v(n);
 if(!cin.read(reinterpret_cast<char*>(v.data()),sizeof(T)*n))throw runtime_error("short stream");
 return v;
}
unsigned num(){return read<unsigned>(1)[0];}
int main(int argc,char** argv){
 if(argc!=3)return 1;
 NifFile f;
 if(f.Load(filesystem::path(argv[1])))return 2;
 auto shapes=f.GetShapes();
 map<unsigned,bool> kept;
 unsigned total=0,groups=num();
 for(unsigned g=0;g<groups;++g){
  unsigned at=num(),nv=num(),nt=num(),color=num();
  if(at>=shapes.size()||kept[at]||!nv||nv>65535||!nt||nt>65535)return 3;
  kept[at]=true;
  auto pos=read<Vector3>(nv);auto uv=read<Vector2>(nv);auto nor=read<Vector3>(nv);
  auto rgb=color?read<uint8_t>(3*nv):vector<uint8_t>();
  auto tri=read<Triangle>(nt);
  auto* s=dynamic_cast<BSTriShape*>(shapes[at]);
  if(!s)return 4;
  s->Create(f.GetHeader().GetVersion(),&pos,&tri,&uv,&nor);
  f.CalcTangentsForShape(s);
  auto* shader=dynamic_cast<BSLightingShaderProperty*>(f.GetShader(s));
  if(!shader)return 5;
  shader->SetVertexColors(color!=0);
  if(color){
   vector<Color4> c;c.reserve(nv);
   for(size_t i=0;i<rgb.size();i+=3)c.emplace_back(rgb[i]/255.f,rgb[i+1]/255.f,rgb[i+2]/255.f,1.f);
   f.SetColorsForShape(s,c);
  }
  total+=nt;
 }
 for(unsigned i=0;i<shapes.size();++i)if(!kept[i])f.DeleteShape(shapes[i]);
 if(f.Save(filesystem::path(argv[2])))return 6;
 NifFile back;
 if(back.Load(filesystem::path(argv[2]))||back.GetShapes().size()!=groups)return 7;
 for(auto* s:back.GetShapes()){
  vector<Triangle> t;s->GetTriangles(t);total-=t.size();
  if(!s->HasNormals()||!s->HasTangents())return 8;
 }
 return total?9:0;
}
