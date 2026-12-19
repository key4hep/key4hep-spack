#!/bin/bash

# This script sets up the Key4hep software stack from CVMFS for the nightlies

function usage() {
    echo "Usage: source /cvmfs/sw-nightlies.hsf.org/key4hep/setup.sh [--spack] [--lcg] [--latest-tags] [-c <compiler>] [-r <release>] [-d] [--list-releases [distribution]] [--list-packages [distribution]]"
    echo "       Default setup: LCG on AlmaLinux 9/10 and Ubuntu 26; Spack on Ubuntu 24"
    echo "       -c <compiler> : select the compiler (for LCG on AlmaLinux 9/10: gcc16 only, the default)"
    echo "       -d           : setup the debug version of the software stack"
    echo "       --lcg        : source the LCG devkey-head view from CVMFS (the default on AlmaLinux 9/10 and Ubuntu 26; supports only -d, -r and -c on AlmaLinux 9/10)"
    echo "       --latest-tags: source the LCG devkey view with the latest tags instead of devkey-head (LCG only; supports the same platforms and options)"
    echo "       --spack      : source the spack-based Key4hep nightly stack (the default on Ubuntu 24; required for the listing options on AlmaLinux 9; not available on AlmaLinux 10 or Ubuntu 26)"
    echo "       -r <release> : setup a specific release, if not specified the latest release will be used (also used for --list-packages)"
    echo "                      for --spack the release is a date (see --list-releases), for --lcg it is a day of the week (Mon, Tue, Wed, Thu, Fri, Sat) or latest; there are no Sunday builds"
    echo "       --help, -h   : print this help message"
    echo "       --list-releases [distribution] : list available releases for the specified distribution (--spack only, almalinux, ubuntu). By default (no OS is specified) it will list the releases for the detected distribution (not supported for AlmaLinux 10 or Ubuntu 26)"
    echo "       --list-packages [distribution] : list available packages and their versions for the specified distribution (--spack only, almalinux, ubuntu). By default (no OS is specified) it will list the packages for the detected distribution (not supported for AlmaLinux 10 or Ubuntu 26)"
    echo "       On AlmaLinux 9, use --spack --list-releases or --spack --list-packages to access the listings"
    echo "In addition, after sourcing, the command k4_local_repo can be used to add the current repository to the environment"
    echo "It will delete all the existing paths containing the repository name and add some predefined paths to the environment"
}

function check_release() {
if [[ "$1" = "-r" && -n "$2" && (! -d "/cvmfs/sw-nightlies.hsf.org/key4hep/releases/$2" || -z "$(/usr/bin/ls "/cvmfs/sw-nightlies.hsf.org/key4hep/releases/$2" | grep $3)") ]]; then
        echo "Release $2 with build type $build_type not found, this is a list of the available releases:"
        list_releases $3
        echo "Aborting..."
        return 1
    fi
    return 0
}

function list_releases() {
    if [ -z "$1" ]; then
        os=$os
    else
        os=$1
    fi
    if [ "$os" = "almalinux" ] || [ "$os" = "almalinux9" ]; then
        name="almalinux9"
        if [ -z "$compiler" ]; then
            compiler="gcc14"
        fi
    elif [ "$os" = "ubuntu" ] || [ "$os" = "ubuntu24" ]; then
        name="ubuntu24"
    else
        echo "Unsupported OS, aborting..."
        usage
        return 1
    fi
    echo "Compiler is $compiler"
    find /cvmfs/sw-nightlies.hsf.org/key4hep/releases/ -maxdepth 2 -type d -name "*$name*$compiler*$build_type*" |
    \awk -F/ '{print $(NF-1)}' | sort
    unset compiler
}

function list_packages() {
    if [ -z "$1" ]; then
        os=$os
    else
        os=$1
    fi
    if [ "$os" = "almalinux" ] || [ "$os" = "almalinux9" ]; then
        name="almalinux9"
        if [ -z "$compiler" ]; then
            compiler="gcc14"
        fi
    elif [ "$os" = "ubuntu" ] || [ "$os" = "ubuntu24" ]; then
        name="ubuntu24"
    else
        echo "Unsupported OS, aborting..."
        usage
        return 1
    fi

    previous_scratch_releases=()
    while IFS= read -r line; do
        previous_scratch_releases+=("$line")
    done < <(find /cvmfs/sw-nightlies.hsf.org/key4hep/releases/ -maxdepth 3 -mindepth 3 -type f -name ".scratch" | grep "$name" | grep "$compiler" | grep opt | sort | xargs -n1 dirname)
    for release in "${previous_scratch_releases[@]}"; do
        # Get the latest previous or equal date
        if [[ "$(basename $(dirname $release))" = "$rel" ]] || [[ "$(basename $(dirname $release))" < "$rel" ]]; then
            latest_previous_release=$release
        fi

    done

    # Define an array containing the paths to the folders
    folders=("$latest_previous_release")
    if [ "$build_type" = "dbg" ] && [ -d $(echo $latest_previous_release | sed 's/opt/dbg/') ]; then
        folders+=($(echo $latest_previous_release | sed 's/opt/dbg/'))
    fi
    folders+=(/cvmfs/sw-nightlies.hsf.org/key4hep/releases/$rel/*$name*$compiler*-*$build_type*)

    declare -A package_versions

    for folder in "${folders[@]}"; do
        for package in $(ls $folder); do
            package_name=$(basename "$package")
            version_string=$(ls $folder/$package_name -t | head -n 1)
            package_version=$(echo "$version_string" | awk '{if ($NF ~ /develop/) {split($NF,arr,"_"); printf "%s", arr[1]} else {split($(NF),arr,"-"); printf "%s", arr[1]; for (i=2; i<length(arr); i++) printf "-%s", arr[i] } printf "\n" }')
            package_versions["$package_name"]="$package_version"
        done
    done

    # Print the final version for each package
    if [ -z "$ZSH_VERSION" ]; then
        # Bash
        for package_name in $(printf "%s\n" "${!package_versions[@]}" | sort); do
            package_version="${package_versions[$package_name]}"
            echo "$package_name $package_version"
        done
    else
        # Zsh
        for key in ${(ok)package_versions}; do
            echo "$key $package_versions[$key]" | tr -d '"'
        done
    fi

    unset compiler
}


_replace_marlin_dll() {
    # replace the library on MARLIN_DLL with the local one (if any)
    local pkg_name=${1}
    local install_prefix=${2}
    # in LCG views only the symlink target has the package in its path
    local old_lib=$(echo ${MARLIN_DLL} | tr ":" "\n" | while read -r lib; do
        realpath -q "${lib}" | grep -qE "/${pkg_name}/" && echo "${lib}"
    done)
    if [ -n "${old_lib}" ]; then
        local lib_name=$(basename ${old_lib})
        local new_lib=$(pwd)/${install_prefix}/lib/${lib_name}
        export MARLIN_DLL=$(echo ${MARLIN_DLL%:} | tr ":" "\n" | grep -Fxv "${old_lib}" | tr "\n" ":")${new_lib}
        echo "Replaced library on MARLIN_DLL: old: '${old_lib}'"
        echo "                                new: '${new_lib}'"
    fi
}

k4_local_repo() {
    local install positional_count i arg current_repo pyversion var
    local custom_name=""
    install="install"
    positional_count=0

    for ((i=1; i<=$#; i++)); do
        eval arg=\$$i
        case $arg in
            -h|--help)
                echo "Usage: k4_local_repo [--name <NAME>] [-h] [install] "
                echo "       --name <NAME> : the name of the repository to use in environment variables (default: inferred from directory name)"
                echo "       -h            : print this help message"
                echo "       install       : the directory where the software is installed (default: ./install)"
                echo "Run the function from the directory where the repository is located."
                return 0
                ;;
            --name)
                ((i++))
                eval custom_name=\$$i
                ;;
            *)
                if [ $positional_count -eq 0 ]; then
                    if [[ $arg == -* ]]; then
                        echo "Error: unknown option '$arg'"
                        return 1
                    fi
                    install=$arg
                    ((positional_count++))
                fi
                ;;
        esac
    done

    # if lcg
    if [ $lcg_setup -eq 1 ]; then
        echo "With LCG views, k4_local_repo won't remove paths to the current repository in the stack"
        echo "The version in the stack will be always findable. It's possible that this causes issue, please report them"
    fi

    if [ -n "$custom_name" ]; then
        current_repo="$custom_name"
    else
    current_repo="$(basename "$PWD")"
    fi
    current_repo=$(printf '%s' "$current_repo" | tr '[:upper:]' '[:lower:]' | tr -d '-')
    export PATH=$(echo $PATH | tr ":" "\n" | grep -Ev "/${current_repo}/" | tr "\n" ":")
    export ROOT_LIBRARY_PATH=$(echo $ROOT_LIBRARY_PATH | tr ":" "\n" | grep -Ev "/${current_repo}/" | tr "\n" ":")
    export LD_LIBRARY_PATH=$(echo $LD_LIBRARY_PATH | tr ":" "\n" | grep -Ev "/${current_repo}/" | tr "\n" ":")
    export PYTHONPATH=$(echo $PYTHONPATH | tr ":" "\n" | grep -Ev "/${current_repo}/" | tr "\n" ":")
    export CMAKE_PREFIX_PATH=$(echo $CMAKE_PREFIX_PATH | tr ":" "\n" | grep -Ev "/${current_repo}/" | tr "\n" ":")
    export PKG_CONFIG_PATH=$(echo $PKG_CONFIG_PATH | tr ":" "\n" | grep -Ev "/${current_repo}/" | tr "\n" ":")
    export ROOT_INCLUDE_PATH=$(echo $ROOT_INCLUDE_PATH | tr ":" "\n" | grep -Ev "/${current_repo}/" | tr "\n" ":")
    export GAUDI_PLUGIN_PATH=$(echo $GAUDI_PLUGIN_PATH | tr ":" "\n" | grep -Ev "/${current_repo}/" | tr "\n" ":")
    _replace_marlin_dll ${current_repo} ${install}
    export PATH=$PWD/$install/bin:$PATH
    export ROOT_LIBRARY_PATH=$PWD/$install/lib:$PWD/$install/lib64:$ROOT_LIBRARY_PATH
    export LD_LIBRARY_PATH=$PWD/$install/lib:$PWD/$install/lib64:$LD_LIBRARY_PATH
    # Get the python version for the site-packages directories
    pyversion=$(python -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
    export PYTHONPATH=$PWD/$install/python:$PWD/$install/lib/python${pyversion}/site-packages:$PWD/$install/lib64/python${pyversion}/site-packages:$PYTHONPATH
    export CMAKE_PREFIX_PATH=$PWD/$install:$CMAKE_PREFIX_PATH
    export PKG_CONFIG_PATH=$PWD/$install/lib/pkgconfig:$PKG_CONFIG_PATH
    export ROOT_INCLUDE_PATH=$PWD/$install/include:$ROOT_INCLUDE_PATH
    export GAUDI_PLUGIN_PATH=$PWD/$install/lib/gaudi-plugins:$PWD/$install/lib64/gaudi-plugins:$PWD/$install/lib:$PWD/$install/lib64:$GAUDI_PLUGIN_PATH
    for var in $(env | sed -n 's/^\([A-Za-z0-9_]*\)=.*/\1/p' | grep -ix "${current_repo}_dir"); do
        export ${var}=$PWD/$install
        echo "Set ${var} to $PWD/$install"
    done
    if [ "$current_repo" = "dd4hep" ]; then
        export DD4hepINSTALL=$PWD/$install
        export DD4HEP=$PWD/$install/examples
        echo "Set DD4hepINSTALL and DD4HEP to the local installation"
    fi
    if [ "$current_repo" = "k4geo" ]; then
        export LCGEO=$PWD
        export K4GEO=$PWD
        export lcgeo_DIR=$PWD
        export k4geo_DIR=$PWD
        echo "Added LCGEO, K4GEO, lcgeo_DIR and k4geo_DIR to the environment"
    fi
    echo "Added $PWD/$install to the environment and removed any paths containing /${current_repo}/"
    echo "Some variables may have to be updated manually to point to the local installation"
}

build_type=opt
lcg_setup=1
lcg_view="devkey-head"
setup_requested=0

for ((i=1; i<=$#; i++)); do
    eval arg=\$$i
    eval "argn=\${$((i+1)):-}"
    case $arg in
        --lcg)
            lcg_setup=1
            setup_requested=1
            ;;
        --spack)
            echo "WARNING: Spack nightly builds are no longer built and the existing builds are outdated. The --spack option will soon fail."
            lcg_setup=0
            setup_requested=1
            ;;
        --latest-tags)
            lcg_view="devkey"
            ;;
        -d)
            build_type=dbg
            ;;
        -h|--help)
            usage
            return 0
            ;;
    esac
done

if [[ "$(grep -E '^ID=' /etc/os-release)" = 'ID="almalinux"' && "$(grep -E 'VERSION_ID' /etc/os-release)" = VERSION_ID=\"9* ]] ||
     [[ "$(grep -E '^ID=' /etc/os-release)" = 'ID="rhel"' && "$(grep -E 'VERSION_ID' /etc/os-release)" = VERSION_ID=\"9* ]] ||
     [[ "$(grep -E '^ID=' /etc/os-release)" = 'ID="rocky"' && "$(grep -E 'VERSION_ID' /etc/os-release)" = VERSION_ID=\"9*  ]]; then
    os="almalinux9"
elif [[ "$(grep -E '^ID=' /etc/os-release)" = 'ID="almalinux"' && "$(grep -E 'VERSION_ID' /etc/os-release)" = VERSION_ID=\"10* ]] ||
     [[ "$(grep -E '^ID=' /etc/os-release)" = 'ID="rhel"' && "$(grep -E 'VERSION_ID' /etc/os-release)" = VERSION_ID=\"10* ]] ||
     [[ "$(grep -E '^ID=' /etc/os-release)" = 'ID="rocky"' && "$(grep -E 'VERSION_ID' /etc/os-release)" = VERSION_ID=\"10* ]]; then
    os="almalinux10"
elif [[ "$(grep -E '^ID=' /etc/os-release)" = 'ID=ubuntu' && "$(grep -E 'VERSION_ID' /etc/os-release)" = 'VERSION_ID="24.04"' ]] ||
     [[ "$(grep -E '^ID=' /etc/os-release)" = 'ID=pop' && "$(grep -E 'VERSION_ID' /etc/os-release)" = 'VERSION_ID="24.04"' ]]; then
    os="ubuntu24"
elif [[ "$(grep -E '^ID=' /etc/os-release)" = 'ID=ubuntu' && "$(grep -E 'VERSION_ID' /etc/os-release)" = 'VERSION_ID="26.04"' ]] ||
     [[ "$(grep -E '^ID=' /etc/os-release)" = 'ID=pop' && "$(grep -E 'VERSION_ID' /etc/os-release)" = 'VERSION_ID="26.04"' ]]; then
    os="ubuntu26"
else
    echo "Unsupported OS or OS couldn't be correctly detected, aborting..."
    echo "Supported OSes are: AlmaLinux/RockyLinux/RHEL 9/10, Ubuntu 24.04, and Ubuntu 26.04"
    return 1
fi

if [ $setup_requested -eq 0 ] && [ "$os" = "ubuntu24" ]; then
    lcg_setup=0
fi

if [ $lcg_setup -eq 0 ] && [ "$lcg_view" = "devkey" ]; then
    echo "The --latest-tags flag is only supported with the LCG setup. Use --lcg --latest-tags on a supported platform."
    return 1
fi

if { [ "$os" = "almalinux10" ] || [ "$os" = "ubuntu26" ]; } && [ $lcg_setup -eq 0 ]; then
    echo "The spack-based nightly stack is not available for $os. Use the default LCG ${lcg_view} setup instead."
    return 1
fi

if [ $lcg_setup -eq 1 ]; then
    lcg_compiler_request=""
    lcg_release="latest"
    for ((i=1; i<=$#; i++)); do
        eval arg=\$$i
        eval "argn=\${$((i+1)):-}"
        case "$arg" in
            --lcg|--latest-tags|-d)
                ;;
            -r)
                case "$argn" in
                    Mon|Tue|Wed|Thu|Fri|Sat|latest)
                        lcg_release="$argn"
                        ((i++))
                        ;;
                    Sun)
                        echo "LCG nightlies are not built on Sunday, aborting..."
                        return 1
                        ;;
                    *)
                        echo "Unsupported release ${argn:-<none>} for --lcg, aborting..."
                        echo "The LCG nightly releases are Mon, Tue, Wed, Thu, Fri, Sat, or latest"
                        usage
                        return 1
                        ;;
                esac
                ;;
            -c)
                if [ "$os" != "almalinux9" ] && [ "$os" != "almalinux10" ]; then
                    echo "The -c flag is only supported on AlmaLinux 9/10 for the ${lcg_view} setup, aborting..."
                    usage
                    return 1
                elif [ "$argn" = "gcc16" ]; then
                    lcg_compiler_request="$argn"
                    ((i++))
                else
                    echo "Unsupported compiler ${argn:-<none>} for --lcg, aborting..."
                    usage
                    return 1
                fi
                ;;
            *)
                echo "The ${lcg_view} setup only supports --latest-tags, -d, -r <day> and, on AlmaLinux 9/10, -c gcc16. Use --spack to access other options (--list-releases, --list-packages)."
                usage
                return 1
                ;;
        esac
    done

    if [ "$os" != "almalinux9" ] && [ "$os" != "almalinux10" ] && [ "$os" != "ubuntu26" ]; then
        echo "Unsupported OS for the ${lcg_view} setup, aborting..."
        echo "Supported OSes are: AlmaLinux/RockyLinux/RHEL 9/10 and Ubuntu 26.04. Use --spack for Ubuntu 24.04."
        return 1
    fi

    if [ -n "${KEY4HEP_STACK:-}" ]; then
        echo "The Key4hep software stack is already set up, please start a new shell to avoid conflicts"
        return 1
    fi

    lcg_arch_tag="x86_64"
    if [ "$os" = "ubuntu26" ]; then
        echo "Ubuntu 26.04 detected"
        echo "Ubuntu 26 is only available through the LCG ${lcg_view} view"
        echo "Note: --list-releases and --list-packages are not supported for Ubuntu 26"
        lcg_os_tag="ubuntu2604"
        lcg_compiler_tag="gcc15"
    else
        lcg_os_tag="el${os#almalinux}"
        lcg_compiler_tag="${lcg_compiler_request:-gcc16}"
    fi
    lcg_setup_script="/cvmfs/sft-nightlies.cern.ch/lcg/views/${lcg_view}/${lcg_release}/${lcg_arch_tag}-${lcg_os_tag}-${lcg_compiler_tag}-${build_type}/setup.sh"
    if [ ! -f "$lcg_setup_script" ]; then
        echo "LCG setup script not found at: $lcg_setup_script"
        if [ "$lcg_release" != "latest" ]; then
            echo "Available releases: $(/usr/bin/ls /cvmfs/sft-nightlies.cern.ch/lcg/views/${lcg_view}/ | grep -v latest | tr '\n' ' ')"
        fi
        return 1
    fi

    if [ "$lcg_release" = "latest" ]; then
        echo "Sourcing the latest LCG ${lcg_view} view from CVMFS (use --spack to source the spack-based nightly stack)"
    else
        echo "Sourcing the LCG ${lcg_view} view from ${lcg_release} from CVMFS (use --spack to source the spack-based nightly stack)"
    fi
    # echo "Use the following command to reproduce the current environment: "
    # echo ""
    # command="source /cvmfs/sw-nightlies.hsf.org/key4hep/setup.sh --lcg"
    # if [ "$build_type" = "dbg" ]; then
    #     command+=" -d"
    # fi
    # echo "        $command"
    # echo ""
    source "$lcg_setup_script"
    return 0
fi

rel="latest-$build_type"
release_requested=0
for ((i=1; i<=$#; i++)); do
    eval arg=\$$i
    eval "argn=\${$((i+1)):-}"
    if [ "$arg" = "-r" ]; then
        if [ -z "$argn" ]; then
            echo "No release specified after -r, aborting..."
            usage
            return 1
        fi
        rel="$argn"
        release_requested=1
        ((i++))
    fi
done

if [ $release_requested -eq 1 ]; then
    check_release -r "$rel" "$os"
    if [ $? -ne 0 ]; then
      return 1
    fi
fi

for ((i=1; i<=$#; i++)); do
    eval arg=\$$i
    eval "argn=\${$((i+1)):-}"
    case $arg in
        --help|-h)
            usage
            return 0
            ;;
        --spack|--lcg)
            ;;
        -c)
            if [ "$os" = "almalinux9" ]; then
                if [ -z "$argn" ]; then
                    compiler="gcc14"
                    echo "No compiler specified, using the default gcc 14.2.1 compiler"
                elif [ "$argn" = "system" ]; then
                    compiler="gcc11"
                    echo "Using the system compiler"
                else
                    echo "Unsupported compiler $argn, aborting..."
                    usage
                    return 1
                fi
            else
                echo "The -c flag is only supported on AlmaLinux 9, aborting..."
                usage
                return 1
            fi
            ;;
        --list-releases)
            if [ -z "$argn" ]; then
                list_releases $os
                return 0
            elif [ -n "$argn" ] && [[ "$argn" =~ ^(almalinux|ubuntu) ]]; then
                list_releases $argn
                return 0
            else
                echo "Unsupported OS $argn, aborting..."
                usage
                return 1
            fi
            ;;
        --list-packages)
            if [ -z "$argn" ]; then
                list_packages $os
                return 0
            elif [ -n "$argn" ] && [[ "$argn" =~ ^(almalinux|ubuntu) ]]; then
                list_packages $argn
                return 0
            else
                echo "Unsupported OS $argn, aborting..."
                usage
                return 1
            fi
            ;;
        -d)
            ;;
        -r)
            ((i++))
            ;;
        *)
            eval "prev=\${$((i-1))}"
            if [ "$prev" != "-r" ] && [ "$prev" != "-c" ]; then
                echo "Unknown argument $arg, it will be ignored"
                # usage
                # return 1
            fi
            ;;
    esac
done

if [ -z "${compiler:-}" ]; then
    if [ "$os" = "almalinux9" ]; then
        compiler="gcc14"
    elif [ "$os" = "ubuntu24" ]; then
        compiler="gcc13"
    fi
fi

# Override the choice if sourcing a release before 2024-09-21
if [ "$(echo $rel | grep -E '^2024-09-[0-9]{2}$')" ] && [ "$(date -d $rel +%s)" -lt "$(date -d '2024-09-21' +%s)" ]; then
    compiler="gcc11"
fi


k4path=$(/usr/bin/ls -rd /cvmfs/sw-nightlies.hsf.org/key4hep/releases/$rel/*$os*$compiler*$build_type | head -n1)

if [ -z "$k4path" ] || [ ! -d "$k4path" ]; then
    echo "Key4hep nightly stack not found for release $rel, OS $os, compiler $compiler, and build type $build_type"
    return 1
fi

if [ -n "${KEY4HEP_STACK:-}" ]; then
    echo "The Key4hep software stack is already set up, please start a new shell to avoid conflicts"
    return 1
fi

if [ "$os" = "almalinux9" ]; then
    echo "AlmaLinux/RockyLinux/RHEL 9 detected"
elif [ "$os" = "ubuntu24" ]; then
    echo "Ubuntu 24.04 detected"
fi


setup_script_path=$(/usr/bin/ls -t1 $k4path/key4hep-stack/*/setup.sh | head -1)
setup_actual=$(readlink -f $setup_script_path)
if [ -z "$setup_actual" ] || [ ! -f "$setup_actual" ]; then
    echo "Key4hep nightly setup script not found in $k4path"
    return 1
fi
export key4hep_stack_version=$(echo "$setup_actual"| grep -Po '(?<=key4hep-stack/)(.*)(?=-[[:alnum:]]{6}/)')

# For SWAN
if [ -n "${LCG_VERSION:-}" ]; then
    echo "A LCG stack has been sourced, unsetting the following variables to avoid conflicts:"
    echo "CMAKE_PREFIX_PATH CPPYY_BACKEND_LIBRARY LD_LIBRARY_PATH PKG_CONFIG_PATH PYTHONHOME PYTHONPATH"
    unset CMAKE_PREFIX_PATH CPPYY_BACKEND_LIBRARY LD_LIBRARY_PATH PKG_CONFIG_PATH PYTHONHOME PYTHONPATH
fi

if [ "${rel}" = "latest" ]; then
    echo "Setting up the latest Key4hep software stack from CVMFS"
    echo "Note that you are using the latest stack, which may point to a newer stack in the future"
else
    echo "Setting up the Key4hep software stack nightly build ${rel} from CVMFS"
fi
command="source /cvmfs/sw-nightlies.hsf.org/key4hep/setup.sh -r $(basename $(dirname $(dirname $(dirname $(dirname $setup_actual)))))"
if [ "$build_type" = "dbg" ]; then
    command+=" -d"
fi
if [ "$os" = "almalinux9" ] && [ "$compiler" != "gcc14" ]; then
    command+=" -c $compiler"
fi
echo "Use the following command to reproduce the current environment: "
echo ""
echo "        $command"
echo ""
echo "Nightly builds are intended for testing and development, if you need a stable environment use the releases"
echo "If you have any issues, comments or requests, open an issue at https://github.com/key4hep/key4hep-spack/issues"
source ${setup_actual}
