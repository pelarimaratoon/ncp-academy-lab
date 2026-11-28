# UC-018: Kubernetes: node, pod, namespace, job

| | |
|---|---|
| Level | 1 - Beginner |
| Area | Kubernetes |
| Source material | Day 5 U5.2 (Kubernetes Overview) |
| Type | THEORY, concept/design with answer key (not executed) |
| Estimated time | 15 min |
| Test status | not tested yet |

## Goal

Know the basic Kubernetes objects and the control plane components.

## Steps

1. Name the components: kube-apiserver, etcd, scheduler, controller-manager, kubelet, kube-proxy.
2. Tell Pod, Job, Deployment, DaemonSet, Namespace and Service apart.

## Solution

```bash
Pod       : one or more containers sharing networking/storage.
Job       : runs a pod to completion (good for batch training).
Deployment: keeps the number of pod replicas running.
DaemonSet : one pod replica on every node (e.g. monitoring agent, drivers).
Namespace : isolated environment for multi-tenancy, can get a resource quota.
Service   : networking (ClusterIP, NodePort, LoadBalancer).
```

## Questions and answers

<details><summary>Who picks the node for a pod?</summary>

kube-scheduler, based on resource requests (e.g. 1 GPU) and the nodes that qualify.
</details>
