"""Update only Genesis program files. Never execute files retrieved from the mirror."""
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import tempfile

SOURCE = "https://github.com/miduo100/3d-virtual-world.git"
OWNER = "miduo100"
AGENT = "agent-virtual-world"
TOPICS = frozenset({"ai-world-builder", AGENT, "genesis-world-sdk",
                    "virtual-world-federation", "genesis-world-examples", "genesis-pets"})
STATE = ".github/genesis-sync.json"
ROOT = {"package.json", "package-lock.json", "LICENSE", "EULA.md",
        "PATENT_DISCLOSURE.md", "PATENT_DISCLOSURE_EN.md", "scripts/syncAgentSamples.js",
        "public/models/blockman_tpose.glb", "public/models/vox/monu10.vox",
        "examples/agent-client/ai-chat-loop.mjs", "examples/agent-client/ai-live.mjs",
        "examples/agent-client/loop-addressing.mjs", "examples/agent-client/node-agent.mjs",
        "tools/scene_health_check.js"}
# Only the reviewed built-in assets and index tool. Never include general upload folders.
ROOT.update({
    "public/audio/genesis-v1/attack1-1.wav",
    "public/audio/genesis-v1/attack2-1.wav",
    "public/audio/genesis-v1/attack3-1.wav",
    "public/audio/genesis-v1/attack_slash-1.wav",
    "public/audio/genesis-v1/attack_stab-1.wav",
    "public/audio/genesis-v1/attack_swing-1.wav",
    "public/audio/genesis-v1/attack_uppercut-1.wav",
    "public/audio/genesis-v1/cat_greet-1.wav",
    "public/audio/genesis-v1/cat_greet-2.wav",
    "public/audio/genesis-v1/cat_happy-1.wav",
    "public/audio/genesis-v1/cat_happy-2.wav",
    "public/audio/genesis-v1/dog_greet-1.wav",
    "public/audio/genesis-v1/dog_greet-2.wav",
    "public/audio/genesis-v1/dog_happy-1.wav",
    "public/audio/genesis-v1/dog_happy-2.wav",
    "public/audio/genesis-v1/hit-1.wav",
    "public/audio/genesis-v1/hit-2.wav",
    "public/audio/genesis-v1/hit_impact-1.wav",
    "public/audio/genesis-v1/hit_impact-2.wav",
    "public/audio/genesis-v1/hit_impact-3.wav",
    "public/audio/genesis-v1/jump-1.wav",
    "public/audio/genesis-v1/jump-2.wav",
    "public/audio/genesis-v1/land-1.wav",
    "public/audio/genesis-v1/land-2.wav",
    "public/audio/genesis-v1/land_heavy-1.wav",
    "public/audio/genesis-v1/land_heavy-2.wav",
    "public/audio/genesis-v1/run-1.wav",
    "public/audio/genesis-v1/run-2.wav",
    "public/audio/genesis-v1/run-3.wav",
    "public/audio/genesis-v1/run-4.wav",
    "public/audio/genesis-v1/sprint_start-1.wav",
    "public/audio/genesis-v1/sprint_start-2.wav",
    "public/audio/genesis-v1/walk-1.wav",
    "public/audio/genesis-v1/walk-2.wav",
    "public/audio/genesis-v1/walk-3.wav",
    "public/audio/genesis-v1/walk-4.wav",
    "public/css/ui-preview-landscape.svg",
    "public/images/pet-wechat-qr.png",
    "public/models/npc-studio/bot.glb",
    "public/models/npc-studio/guard.glb",
    "public/models/npc-studio/guide.glb",
    "public/models/npc-studio/keeper.glb",
    "public/models/npc-studio/sage.glb",
    "public/models/npc-studio/smith.glb",
    "public/models/threejs-samples/Fox.glb",
    "public/models/threejs-samples/attribution.txt",
    "public/models/threejs-samples/modern_city.glb",
    "scripts/build_world_load_cost.js",
})
REQUIRED = {"src/server.js", "src/installer/index.js", "src/installer/page.html",
            "src/routes/mcpBuild/index.js", "public/index.html", "public/admin.html",
            "public/sdk/genesis-sdk.js", "database/00_init_all.sql", "database/init.sql",
            "package.json", "package-lock.json", "LICENSE", "EULA.md",
            "tools/scene_health_check.js", "src/routes/characterTemplates/uploads.js"}
STATIC = {"agent-samples", "agents", "assembly-preview", "css", "i18n",
          "js", "partials", "prompts", "sdk"}
SKIP = re.compile(r"(^|[._/-])(backup|bak|tmp|dump|export|node_modules|private[-_]key)([._/-]|$)", re.I)


def git(repo, *args, data=None, env=None):
    return subprocess.run(["git", "-C", str(repo), *args], input=data, stdout=subprocess.PIPE,
                          check=True, env=env).stdout


def text(repo, *args):
    return git(repo, *args).decode().strip()


def include(name):
    if name in ROOT:
        return True
    parts = name.split("/")
    if any(not p or p.startswith(".") for p in parts) or SKIP.search(name):
        return False
    if any(p.lower() in {"uploads", "upload", "logs", "secrets"} for p in parts[:-1]):
        return False
    if parts[-1].lower() in {"credentials.json", "secrets.json", "config.local.json"}:
        return False
    ext = PurePosixPath(name).suffix.lower()
    if parts[0] == "src":
        return ext in {".js", ".cjs", ".mjs", ".css", ".sql", ".json", ".html", ".png"}
    if parts[0] == "database":
        return ext == ".sql" and (len(parts) == 2 or parts[1] == "migrations")
    if parts[0] == "public" and len(parts) == 2:
        return ext in {".html", ".txt", ".xml"} and not parts[1].startswith("test_")
    return (parts[0] == "public" and parts[1] in STATIC and
            ext in {".js", ".css", ".html", ".json", ".txt", ".mjs", ".wasm", ".png"})



def files(repo):
    entries = {}
    for record in git(repo, 'ls-tree', '-rz', 'HEAD').split(b'\0'):
        if not record:
            continue
        meta, raw = record.split(b'\t', 1)
        mode, kind, oid = meta.decode('ascii').split()
        name = raw.decode('utf-8')
        if kind != 'blob' or mode not in ('100644','100755'):
            # The source can have unrelated links or submodules. No such
            # entries are copied or silently removed in a target.
            if include(name) or name == STATE:
                raise ValueError('Non-regular program file: '+name)
        entries[name] = (mode, oid)
    return entries


def write_tree(repo, entries):
    """Build a candidate tree in a separate index. Leave the checkout alone."""
    if len({name.casefold() for name in entries}) != len(entries):
        raise ValueError('Case-insensitive path collision')
    with tempfile.TemporaryDirectory() as d:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(d)/'index'))
        data = b''.join(f'{mode} {oid}\t{name}\0'.encode('utf-8')
                        for name,(mode,oid) in sorted(entries.items()))
        git(repo, 'update-index', '-z', '--index-info', data=data, env=env)
        return git(repo, 'write-tree', env=env).decode('ascii').strip()


def program(entries, prefix=''):
    part = {}
    for path, item in entries.items():
        if not path.startswith(prefix):
            continue
        key = path[len(prefix):]
        if not include(key):
            continue
        if item[0] not in ('100644','100755') or re.search(r'[\\:\x00-\x1f]',key):
            raise ValueError('Unsafe program entry: '+key)
        part[key] = item
    return part


def transfer(source, target, oids, partial):
    if not oids:
        return
    payload = ('\n'.join(sorted(oids))+'\n').encode('ascii')
    if partial:
        # Fetch missing program blobs in one batch, never checkout the source.
        git(source, '-c','fetch.negotiationAlgorithm=noop','fetch','--quiet',
            '--no-tags','--no-write-fetch-head','--recurse-submodules=no',
            '--filter=blob:none','--stdin','origin',data=payload)
    pack = git(source,'pack-objects','--stdout',data=payload)
    git(target,'index-pack','--stdin',data=pack)


def validate_target(target, name, current, prefix, bootstrap):
    old = program(current, prefix)
    if bootstrap:
        if STATE in current:
            raise RuntimeError('Topic already initialized')
        return old, None
    if STATE not in current:
        raise RuntimeError('Missing managed program marker')
    state = json.loads(git(target,'cat-file','blob',current[STATE][1]))
    if (state.get('topic') != name or state.get('directory') != prefix
            or state.get('program') != write_tree(target,old)
            or not re.fullmatch('[0-9a-f]{40}',state.get('source',''))):
        raise RuntimeError('Topic program changed independently. Review before syncing.')
    return old, state


def prepare(source, target, name, *, bootstrap=False, partial=False):
    """Return a Git tree without updating the target branch or changing its index."""
    if name not in TOPICS:
        raise ValueError('Unknown topic')
    prefix = 'world/' if name==AGENT else ''
    current = files(target)
    old,state = validate_target(target, name, current, prefix, bootstrap)
    revision = text(source,'rev-parse','HEAD^{commit}')
    desired = program(files(source))
    missing = REQUIRED - desired.keys()
    if missing:
        raise ValueError('Missing release files: '+', '.join(sorted(missing)))
    if bootstrap and old and old != desired:
        raise RuntimeError('Initial import conflicts with existing program files')
    if len(old.keys() - desired.keys()) > 20:
        raise RuntimeError('More than 20 program files would be deleted')
    if state and old == desired:
        return text(target,'rev-parse','HEAD^{tree}')
    needed = {oid for _,oid in desired.values()} - {oid for _,oid in old.values()}
    transfer(source,target,needed,partial)
    tree = write_tree(target,desired)
    manifest = dict(topic=name, directory=prefix, source=revision, program=tree)
    payload=(json.dumps(manifest,sort_keys=True,indent=2)+'\n').encode('utf-8')
    marker=git(target,'hash-object','-w','--stdin',data=payload).decode('ascii').strip()
    for path in old:
        del current[prefix+path]
    current.update({prefix+key:value for key,value in desired.items()})
    current[STATE]=('100644',marker)
    print(f'{name}: {len(desired)} files, program {tree}, source {revision}',flush=True)
    return write_tree(target,current)


def latest(repo):
    head = text(repo,'ls-remote','--exit-code',SOURCE,'refs/heads/master').split()
    if len(head)!=2 or head[1]!='refs/heads/master' or not re.fullmatch('[a-f0-9]{40}',head[0]):
        raise RuntimeError('Cannot identify source master')
    return head[0]


def run():
    full = os.getenv('GITHUB_REPOSITORY','')
    name = full.removeprefix(OWNER+'/')
    repo = Path.cwd()
    parent = text(repo,'rev-parse','HEAD')
    if (os.getenv('GITHUB_ACTIONS')!='true' or full != OWNER+'/'+name or name not in TOPICS
            or os.getenv('GITHUB_REF')!='refs/heads/main' or os.getenv('GITHUB_SHA')!=parent
            or os.getenv('GITHUB_EVENT_NAME') not in {'schedule','workflow_dispatch','push'}):
        raise RuntimeError('Expected main workflow in a configured miduo100 topic')
    _, state = validate_target(repo,name,files(repo),'world/' if name==AGENT else '',False)
    tip = latest(repo)
    if state['source']==tip:
        print('Already current:',tip)
        return
    with tempfile.TemporaryDirectory() as d:
        src = Path(d)/'source'
        git(repo,'clone','-q','--depth=1','--no-checkout','--filter=blob:none',
            '--no-tags','--single-branch','--branch','master',SOURCE,str(src))
        sha = text(src,'rev-parse','HEAD')
        tree = prepare(src,repo,name,partial=True)
        if tree==text(repo,'rev-parse','HEAD^{tree}'):
            print('Program unchanged. No commit needed.')
            return
        if latest(repo)!=sha:
            raise RuntimeError('Source changed while preparing. Retry on the next run.')
        new = text(repo,'-c','user.name=Genesis Publisher',
                   '-c','user.email=41898282+github-actions[bot]@users.noreply.github.com',
                   'commit-tree',tree,'-p',parent,'-m','Sync Genesis program from '+sha)
        with open(os.environ['GITHUB_OUTPUT'],'a',encoding='utf-8') as out:
            print('commit='+new,file=out)


if __name__ == '__main__':
    run()
