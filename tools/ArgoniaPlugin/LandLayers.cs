// A LAND's layers as they are written, the one rule both ground writers keep (the world file's NewWorld.cs and the
// places plugin's Build/Write.cs): an alpha layer that weighs nothing anywhere is left out, and each quadrant's alpha
// layers are numbered again from 0. xLODGen bakes an alpha layer with no opacity points over its whole quadrant, a
// hard square of that texture in the far terrain and on the map.
using System.Collections.Generic;
using System.Linq;
using Mutagen.Bethesda.Skyrim;

public static class LandLayers
{
    public static bool Weighs(AlphaLayer a) => a.AlphaLayerData != null && a.AlphaLayerData.Any(p => p.Opacity > 0);

    // -> how many empty alpha layers were dropped
    public static int DropEmpty(IList<BaseLayer> layers)
    {
        var drop = layers.Where(l => l is AlphaLayer a && !Weighs(a)).ToList();
        foreach (var l in drop) layers.Remove(l);
        foreach (var g in layers.OfType<AlphaLayer>().GroupBy(a => a.Header!.Quadrant))
        {
            ushort k = 0;
            foreach (var a in g.OrderBy(a => a.Header!.LayerNumber)) a.Header!.LayerNumber = k++;
        }
        return drop.Count;
    }
}
