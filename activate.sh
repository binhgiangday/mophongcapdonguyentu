# Source this file in Bash after running install.sh.
atomistic_repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
atomistic_python="$atomistic_repo/.atomistic-tools/python"
atomistic_native="$atomistic_repo/.pixi/envs/default"
if [[ ! -x "$atomistic_python/bin/python" || ! -x "$atomistic_native/bin/atomsk" ]]; then
    printf 'Run bash "%s/install.sh" first.\n' "$atomistic_repo" >&2
    unset atomistic_repo atomistic_python atomistic_native
    return 1
fi

source "$atomistic_python/bin/activate"
export PATH="$atomistic_native/bin:$PATH"
case ":${LD_LIBRARY_PATH:-}:" in
    *":$atomistic_python/lib:"*) ;;
    *) export LD_LIBRARY_PATH="$atomistic_python/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" ;;
esac
export VK_DRIVER_FILES="${VK_DRIVER_FILES:-$atomistic_native/share/vulkan/icd.d/lvp_icd.x86_64.json}"
export MESA_SHADER_CACHE_DIR="${MESA_SHADER_CACHE_DIR:-$atomistic_repo/.atomistic-tools/cache/mesa}"
unset atomistic_repo atomistic_python atomistic_native
