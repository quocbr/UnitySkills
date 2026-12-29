using System;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
using Newtonsoft.Json;

namespace UnitySkills
{
    /// <summary>
    /// The user's on/off toggles for single skills, actions and groups (UnitySkills > Skills). They apply under every
    /// profile, <see cref="SurfaceProfileKind.Full"/> included, and to reads as well as writes. Only the panel sets them.
    /// </summary>
    public static partial class SkillsSurfaceProfile
    {
        internal static readonly string DisabledPrefsPrefix =
            "UnitySkills_Disabled_" + Hash128.Compute(Application.dataPath) + "_";
        private static HashSet<string> _disabledSkills;
        private static HashSet<string> _disabledCategories;

        private static HashSet<string> DisabledSkills => _disabledSkills ??= LoadDisabledSkills();
        private static HashSet<string> DisabledCategories => _disabledCategories ??= LoadDisabled("Categories");

        private static HashSet<string> LoadDisabled(string suffix)
        {
            try
            {
                var names = JsonConvert.DeserializeObject<string[]>(EditorPrefs.GetString(DisabledPrefsPrefix + suffix, "[]"));
                return new HashSet<string>(names ?? Array.Empty<string>(), StringComparer.OrdinalIgnoreCase);
            }
            catch (JsonException)
            {
                return new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            }
        }

        /// <summary>
        /// Loads the disabled skill entries and, once per project, turns the standalone names stored before 3.5 into
        /// the actions that replaced them. The marker matters: <c>asset_import</c> is both a retired name and a current skill.
        /// </summary>
        private static HashSet<string> LoadDisabledSkills()
        {
            var entries = LoadDisabled("Skills");
            var migratedKey = DisabledPrefsPrefix + "SkillsMigrated";
            if (EditorPrefs.GetBool(migratedKey, false)) return entries;

            entries = MigrateLegacyDisabled(entries, DisabledCategories);
            EditorPrefs.SetString(DisabledPrefsPrefix + "Skills", JsonConvert.SerializeObject(entries));
            // No skill declares these groups any more, so the panel could never switch them back on.
            DisabledCategories.ExceptWith(EmptyCategories);
            EditorPrefs.SetString(DisabledPrefsPrefix + "Categories", JsonConvert.SerializeObject(DisabledCategories));
            EditorPrefs.SetBool(migratedKey, true);
            return entries;
        }

        /// <summary>
        /// Several retired names can share one action, so this may disable more than the user listed, never less.
        /// A name without a known replacement stays as stored.
        /// </summary>
        internal static HashSet<string> MigrateLegacyDisabled(IEnumerable<string> skills, IEnumerable<string> categories)
        {
            var migrated = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            foreach (var name in skills)
            {
                var keys = SkillMisnomers.EquivalentPermissionKeys.TryGetValue(name, out var key)
                    ? new[] { key }
                    : SkillMisnomers.SuggestedPermissionKeysForLegacyEntry(name);
                // A project's own skill can share a name with the correction table; asset_import is the one reused package name.
                bool stillRegistered = SkillRouter.HasSkill(name) && !name.Equals("asset_import", StringComparison.OrdinalIgnoreCase);
                if (keys.Length == 0 || stillRegistered) migrated.Add(name);
                else migrated.UnionWith(keys);
            }
            foreach (var category in categories)
                if (LegacyCategoryActions.TryGetValue(category, out var moved))
                    migrated.UnionWith(moved);
            return migrated;
        }

        internal static readonly string[] EmptyCategories =
        {
            nameof(SkillCategory.Texture), nameof(SkillCategory.Model), nameof(SkillCategory.URP),
            nameof(SkillCategory.PostProcess), nameof(SkillCategory.Cleaner)
        };

        // Actions whose standalone 3.0 skill belonged to another category. A group the user disabled back then has to
        // keep covering them, and Texture, Model, URP, PostProcess and Cleaner no longer contain any skill at all.
        internal static readonly Dictionary<string, string[]> LegacyCategoryActions =
            new Dictionary<string, string[]>(StringComparer.OrdinalIgnoreCase)
            {
                [nameof(SkillCategory.AssetImport)] = new[] { "asset:get_labels", "asset:labels" },
                [nameof(SkillCategory.Audio)] = new[] { "asset_import:get_settings" },
                [nameof(SkillCategory.Cleaner)] = new[]
                {
                    "project_validate:asset_usage", "project_validate:delete_assets",
                    "project_validate:delete_empty_folders", "project_validate:dependency_tree",
                    "project_validate:duplicate_files", "project_validate:empty_folders",
                    "project_validate:fix_scene_scripts", "project_validate:large_assets",
                    "project_validate:scan_unused_assets", "project_validate:scene_missing_references"
                },
                [nameof(SkillCategory.Debug)] = new[] { "console:get_errors", "console:get_stack_trace", "profiler:system_memory" },
                [nameof(SkillCategory.Model)] = new[]
                {
                    "asset:find", "asset_import:animation_clips", "asset_import:get_animation_clips",
                    "asset_import:get_settings", "asset_import:get_skeleton",
                    "asset_import:material_mapping", "asset_import:mesh_info", "asset_import:set_settings",
                    "asset_import:skeleton"
                },
                [nameof(SkillCategory.Perception)] = new[] { "scene:dependencies", "scene:diff", "scene:export_dependencies", "scene:report" },
                [nameof(SkillCategory.PostProcess)] = new[]
                {
                    "volume:add_component", "volume:get_info", "volume:list", "volume:patch",
                    "volume:remove_component", "volume:set_override"
                },
                [nameof(SkillCategory.Scene)] = new[] { "scene_query:find", "visual_capture:screenshot" },
                [nameof(SkillCategory.Smart)] = new[] { "scene_query:spatial", "scene_query:sql" },
                [nameof(SkillCategory.Texture)] = new[]
                {
                    "asset:find", "asset:get_info", "asset_import:get_platform_settings",
                    "asset_import:get_settings", "asset_import:platform_settings",
                    "asset_import:set_settings", "asset_import:sprite_settings"
                },
                [nameof(SkillCategory.URP)] = new[]
                {
                    "graphics:get_urp_asset", "graphics:list_urp_features", "graphics:urp_asset",
                    "graphics:urp_feature", "graphics:urp_feature_remove", "graphics:urp_renderer"
                },
                [nameof(SkillCategory.Validation)] = new[] { "project_optimize:replace_material", "project_optimize:set_render_layer" },
                [nameof(SkillCategory.Workflow)] = new[]
                {
                    "camera:bookmark_delete", "camera:bookmark_goto", "camera:bookmark_list",
                    "camera:bookmark_set"
                },
            };

        private static void SetDisabled(HashSet<string> entries, string suffix, string name, bool disabled)
        {
            if (!(disabled ? entries.Add(name) : entries.Remove(name))) return;
            EditorPrefs.SetString(DisabledPrefsPrefix + suffix, JsonConvert.SerializeObject(entries));
            RaiseChanged();
        }

        // name is a skill or a "skill:action" permission key; only that exact entry counts here.
        internal static bool IsSkillDisabled(string name) => DisabledSkills.Contains(name);
        internal static bool IsCategoryDisabled(SkillCategory category) => DisabledCategories.Contains(category.ToString());
        internal static bool IsDisabledByUser(string name, SkillCategory category) =>
            IsCategoryDisabled(category) || IsSkillDisabled(name) ||
            IsSkillDisabled(SkillsModeManager.SplitPermissionKey(name).skill);

        internal static void SetSkillDisabled(string name, bool disabled) => SetDisabled(DisabledSkills, "Skills", name, disabled);
        internal static void SetCategoryDisabled(SkillCategory category, bool disabled)
        {
            // Migrate first, or a group switched off now would be migrated as if it were a 3.0 group.
            _ = DisabledSkills;
            SetDisabled(DisabledCategories, "Categories", category.ToString(), disabled);
        }
    }
}

// Producer:Betsy
