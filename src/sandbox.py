import io, tarfile
import docker

client = docker.from_env()

class Sandbox:
    def __init__(self, image="agent-sandbox"):
        self.container = client.containers.run(
            image,
            command="sleep infinity",
            detach=True,
            network_mode="none",
            mem_limit="512m",
            nano_cpus=1_000_000_000,        # 1 CPU
            pids_limit=128,
            cap_drop=["ALL"],
            security_opt=["no-new-privileges"],
            labels={"owner": "issue-fixer"},  # so you can find leftovers
        )

    def run(self, cmd, timeout=60):
        """Run a command inside the sandbox. cmd is a LIST, never a shell string."""
        res = self.container.exec_run(
            ["timeout", str(timeout)] + cmd, workdir="/work"
        )
        out = res.output.decode(errors="replace")
        return res.exit_code, out[-3000:]     # cap the length

    def write_file(self, path, text):
        data = text.encode()
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w") as tar:
            info = tarfile.TarInfo(name=path)
            info.size = len(data)
            info.uid = info.gid = 1000        # owned by "runner"
            tar.addfile(info, io.BytesIO(data))
        buf.seek(0)
        self.container.put_archive("/work", buf)

    def close(self):
        self.container.remove(force=True)

    def __enter__(self): return self
    def __exit__(self, *a): self.close()