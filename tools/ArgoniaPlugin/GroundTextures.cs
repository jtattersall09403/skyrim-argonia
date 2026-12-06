// The ground's texture sets and the grass rule on roads (newworld/sources/ground_textures.json; docs: the world-build
// skill, "Roads and grass").
//
// Normals: a source texture set whose normal slot names no normal map gets the one the file gives it.
// Grass on roads: the engine grows a quadrant's BASE texture's grass all over the quadrant, and an alpha layer's grass
// only where that layer weighs enough. Bethesda's road quadrants (Skyrim.esm, Tamriel) sit on a grassless base with
// the grassy ground as alpha layers at full weight off the road and next to none on it. RoadBase does the same to
// ours: in a quadrant a road reaches, a grassy base swaps places with the quadrant's heaviest road layer (the road
// material becomes the base, the old base an alpha layer of exactly the weight it showed), so the picture is the
// same, the slot count is the same, and the grass stands to the verge.
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;

public sealed class GroundTextures
{
    public Dictionary<string, string> Normals = new();
    public double RoadQuadrantOpacity = 0.5;   // a road layer this heavy somewhere makes the quadrant a road quadrant
    public double RoadVertexOpacity = 0.9;     // a vertex the road holds this much is on the road
    public double GrassOnRoadMax = 0;          // the most grassy layer weight a road vertex may carry: any above 0 grows grass

    // newworld/sources beside a path (the registry's folder), else the repo's, found up from the working folder
    public static string SourcesNear(string path)
    {
        var dir = Path.GetDirectoryName(Path.GetFullPath(path))!;
        if (File.Exists(Path.Combine(dir, "ground_textures.json"))) return dir;
        for (var d = new DirectoryInfo(dir); d != null; d = d.Parent)
            if (File.Exists(Path.Combine(d.FullName, "newworld", "sources", "ground_textures.json"))) return Path.Combine(d.FullName, "newworld", "sources");
        for (var d = new DirectoryInfo(Environment.CurrentDirectory); d != null; d = d.Parent)
            if (File.Exists(Path.Combine(d.FullName, "newworld", "sources", "ground_textures.json"))) return Path.Combine(d.FullName, "newworld", "sources");
        throw new FileNotFoundException("newworld/sources/ground_textures.json not found near " + path);
    }

    public static GroundTextures Load(string sourcesDir)
    {
        var r = JsonDocument.Parse(File.ReadAllText(Path.Combine(sourcesDir, "ground_textures.json"))).RootElement;
        var g = new GroundTextures();
        foreach (var p in r.GetProperty("normals").EnumerateObject()) g.Normals[p.Name] = p.Value.GetProperty("normal").GetString()!;
        var rule = r.GetProperty("road_grass");
        g.RoadQuadrantOpacity = rule.GetProperty("road_quadrant_opacity").GetDouble();
        g.RoadVertexOpacity = rule.GetProperty("road_vertex_opacity").GetDouble();
        g.GrassOnRoadMax = rule.GetProperty("grass_on_road_max").GetDouble();
        return g;
    }
}

public sealed class RoadBase
{
    public readonly HashSet<int> Road, Grassy;
    readonly int quadAt, vertexAt, grassMax;

    public RoadBase(HashSet<int> road, HashSet<int> grassy, GroundTextures gt)
    {
        Road = road; Grassy = grassy;
        quadAt = (int)Math.Ceiling(gt.RoadQuadrantOpacity * 255);
        vertexAt = (int)Math.Ceiling(gt.RoadVertexOpacity * 255);
        grassMax = (int)Math.Floor(gt.GrassOnRoadMax * 255);
    }

    public static RoadBase FromRows(List<JsonElement> rows, GroundTextures gt)
    {
        var road = new HashSet<int>(); var grassy = new HashSet<int>();
        for (var i = 0; i < rows.Count; i++)
        {
            if (rows[i].GetProperty("road").GetBoolean()) road.Add(i);
            if (rows[i].GetProperty("grass").GetArrayLength() > 0) grassy.Add(i);
        }
        return new RoadBase(road, grassy, gt);
    }

    // one shard quadrant: [n, base, mats..., (n-1) x 289 opacity bytes] (tools/newworld/world/texture.py)
    public static (int Base, List<(int Mat, byte[] Op)> Alphas) Decode(byte[] t, int o, int maxL)
    {
        int n = t[o];
        var alphas = new List<(int, byte[])>();
        for (var k = 1; k < n; k++) alphas.Add((t[o + 1 + k], t.AsSpan(o + 1 + maxL + (k - 1) * 289, 289).ToArray()));
        return (t[o + 1], alphas);
    }

    public bool IsRoad(List<(int Mat, byte[] Op)> alphas) => alphas.Any(a => Road.Contains(a.Mat) && a.Op.Max() >= quadAt);

    // The quadrant as it is written: an alpha layer that weighs nothing anywhere is left out (xLODGen bakes an alpha
    // layer with no opacity points over its whole quadrant, a hard square of that texture in the far terrain and on
    // the map), then the road rule below.
    public (int Base, List<(int Mat, byte[] Op)> Alphas) Apply((int Base, List<(int Mat, byte[] Op)> Alphas) q)
    {
        q = (q.Base, q.Alphas.Where(a => a.Op.Any(b => b > 0)).ToList());
        if (!Grassy.Contains(q.Base) || !IsRoad(q.Alphas)) return q;
        var r = Enumerable.Range(0, q.Alphas.Count).Where(k => Road.Contains(q.Alphas[k].Mat) && !Grassy.Contains(q.Alphas[k].Mat))
            .OrderByDescending(k => q.Alphas[k].Op.Sum(b => (int)b)).ThenBy(k => k).First();
        var shown = new byte[289];
        for (var p = 0; p < 289; p++) shown[p] = (byte)Math.Max(0, 255 - q.Alphas.Sum(a => (int)a.Op[p]));
        var alphas = q.Alphas.ToList();
        var newBase = alphas[r].Mat;
        alphas[r] = (q.Base, shown);
        return (newBase, alphas);
    }

    // road vertices (road layers >= the vertex threshold) whose grassy layers weigh more than the threshold
    public int GrassOnRoad(int baseMat, List<(int Mat, byte[] Op)> alphas)
    {
        var n = 0;
        for (var p = 0; p < 289; p++)
        {
            int road = 0, grass = 0, sum = 0;
            foreach (var a in alphas) { sum += a.Op[p]; if (Road.Contains(a.Mat)) road += a.Op[p]; if (Grassy.Contains(a.Mat)) grass += a.Op[p]; }
            if (Road.Contains(baseMat)) road += Math.Max(0, 255 - sum);
            if (road >= vertexAt && grass > grassMax) n++;
        }
        return n;
    }
}
