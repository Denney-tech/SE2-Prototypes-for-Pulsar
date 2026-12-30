using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Runtime.Loader;
using System.Security.Cryptography;
using Keen.VRage.Core.Plugins;

namespace PrototypeLoader
{
    /// <summary>
    /// Stands in Pulsar's list for one prototype of Keen's Prototype Hub. Pulsar downloads the prototype's own zip as the asset "Prototype",
    /// checks its hash and hands over the folder. The prototype runs from a copy among Pulsar's data, because prototypes keep settings and
    /// designs beside their DLL, and Pulsar empties the asset's folder at every update of the game.
    /// </summary>
    public sealed class PrototypePlugin : IPlugin, IDisposable
    {
        const string Harmony = "0Harmony.dll", Stamp = "installed.txt";

        /// <summary>Set by Pulsar before the constructor runs.</summary>
        static Func<string, string, string> GetConfigPath = null;

        readonly PluginHost _host;
        IDisposable _prototype;

        public PrototypePlugin(PluginHost host) => _host = host;

        /// <summary>Called by Pulsar right after the constructor.</summary>
        public void LoadAssets(IReadOnlyDictionary<string, string> assets)
        {
            string package = assets["Prototype"];
            string dll = Directory.GetFiles(package, "*.dll").Select(Path.GetFileName).Single(f => f != Harmony);
            string home = Path.Combine(GetConfigPath("Prototypes", null), Path.GetFileNameWithoutExtension(dll));
            Install(package, home);

            // beside this loader's assembly, so that Harmony and the game's assemblies are those that Pulsar gives its plugins
            Assembly assembly = AssemblyLoadContext.GetLoadContext(typeof(PrototypePlugin).Assembly).LoadFromAssemblyPath(Path.Combine(home, dll));
            Type type = assembly.GetTypes().First(t => !t.IsAbstract && typeof(IPlugin).IsAssignableFrom(t));
            object plugin = type.GetConstructor(new[] { typeof(PluginHost) }) != null ? Activator.CreateInstance(type, _host) : Activator.CreateInstance(type);
            _prototype = plugin as IDisposable;
        }

        public void Dispose() => _prototype?.Dispose();

        /// <summary>Copies the package when it isn't the one that was copied last. What the prototype itself has put there stays.</summary>
        static void Install(string package, string home)
        {
            string[] files = Directory.GetFiles(package, "*", SearchOption.AllDirectories).Select(f => Path.GetRelativePath(package, f))
                .Where(f => f != Harmony).OrderBy(f => f, StringComparer.Ordinal).ToArray();
            string content = string.Join("\n", files.Select(f => Hash(Path.Combine(package, f)) + " " + f));
            string stamp = Path.Combine(home, Stamp);
            if (File.Exists(stamp) && File.ReadAllText(stamp) == content && files.All(f => File.Exists(Path.Combine(home, f)))) return;

            foreach (string file in files)
            {
                string target = Path.Combine(home, file);
                Directory.CreateDirectory(Path.GetDirectoryName(target));
                File.Copy(Path.Combine(package, file), target, true);
            }
            File.WriteAllText(stamp, content);
        }

        static string Hash(string file)
        {
            using FileStream stream = File.OpenRead(file);
            return Convert.ToHexString(SHA256.HashData(stream));
        }
    }
}
