using System.Text.Json;

/// Several commands of the tool in one process, one after another: `many <list>`, where each line of the list is
/// {"args": [...], "out": "<file>"}. Each command's output goes to its file and its return code to <file>.rc. The
/// plugins of the load order are opened once and shared (Survey.Load keeps them while Survey.Keep is set), where
/// each command as its own process started the runtime and opened every plugin again (the quests' read-back and
/// four checks: five processes, each admitted for its own 1.5 to 2.8 GB).
/// Only commands that read are run this way; a command that writes a plugin runs alone.
static class Many
{
    public static int Run(string list, Func<string[], int> dispatch)
    {
        var stdout = Console.Out; var stderr = Console.Error; var worst = 0;
        Survey.Keep = true;
        foreach (var ln in File.ReadLines(list).Where(l => l.Trim().Length > 0))
        {
            var j = JsonDocument.Parse(ln).RootElement;
            var args = j.GetProperty("args").EnumerateArray().Select(x => x.GetString()!).ToArray();
            var path = j.GetProperty("out").GetString()!;
            int rc; var t = System.Diagnostics.Stopwatch.StartNew();
            using (var w = new StreamWriter(path) { AutoFlush = true })
            {
                Console.SetOut(w); Console.SetError(w);
                try { rc = dispatch(args); }
                catch (Exception e) { w.WriteLine(e); rc = 134; }
                finally { Console.SetOut(stdout); Console.SetError(stderr); }
            }
            File.WriteAllText(path + ".rc", rc + "\n");
            Console.WriteLine($"many: {args[0]} rc {rc} in {t.Elapsed.TotalSeconds:F1} s");
            if (rc != 0) worst = 1;
        }
        return worst;
    }
}
