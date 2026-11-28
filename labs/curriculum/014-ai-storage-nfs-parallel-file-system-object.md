# UC-014: AI storage: NFS, parallel file system, object

| | |
|---|---|
| Level | 1 - Beginner |
| Area | Storage |
| Source material | Day 1 U3 (Storage for AI) |
| Type | THEORY, concept/design with answer key (not executed) |
| Estimated time | 20 min |
| Test status | not tested yet |

## Goal

Choose the right kind of storage from the training access pattern.

## Steps

1. Note the access pattern: data is read repeatedly and in random order; checkpoints are written periodically.
2. Compare NFS, parallel/distributed FS and object storage.

## Solution

```bash
NFS             : most common, simple, POSIX, enterprise features (snapshots, replication); good enough performance.
Parallel/dist FS: data spread over many controllers, dedicated client, InfiniBand support; best for large/parallel I/O.
Object          : scales from TB to PB easily, REST (S3) access, no directories; suits data lakes/archives.
HGX internal storage (about 30 TB NVMe) = performance cache, NOT long-term storage.
```

## Questions and answers

<details><summary>Why is read/re-read more important than write for training?</summary>

The dataset is read every epoch in random order; write (checkpoints) becomes more important for large models.
</details>

<details><summary>When does metadata load peak?</summary>

When the application starts and the first data is read.
</details>
