---
title: "Beyond Gigabytes: How AWS HealthOmics Optimizes Genomic Data Storage"
description: "Domain-aware compression, semantic identity and storage economics in genomic sequence stores."
date: "2026-12-04"
tags: ["Storage", "Distributed systems", "Genomics"]
cover: cover.svg
type: deep-dive
status: draft
---
# Beyond Gigabytes: How AWS HealthOmics Optimizes Genomic Data Storage

What happens when a storage engine understands the data it stores? Having worked on HealthOmics during its early development, I find this question more interesting than simply comparing storage prices. This article examines publicly documented service behavior and general compression principles, not confidential implementation details.

## A genome is not a sequencing dataset

A haploid human genome of approximately 3.1 billion bases could theoretically fit in 775 MB using two bits per canonical base. But sequencing measures the genome repeatedly. At 30-fold coverage, an idealized dataset contains 93 billion observed bases. FASTQ represents each base and its quality score as separate characters, so those fields alone require about 186 GB before compression. Identifiers and formatting add more. Real datasets vary.

![Illustrative storage sizes for a haploid genome and 30-fold sequencing.](genome-scale.svg)

FASTA represents sequences; FASTQ adds read identifiers and quality scores; BAM represents binary alignment records; CRAM provides specialized compressed alignment encoding. VCF describes variants rather than raw sequencing observations.

![Anatomy of FASTA, FASTQ and aligned reads.](file-anatomy.svg)

## Compression that understands the domain

A generic compressor discovers recurring byte patterns. A genomic codec can also exploit the structure of reads, alignment positions, repeated identifiers and quality-score distributions. Reference-based compression illustrates the difference: if an aligned read resembles a known reference, encode its position and deviations instead of repeating every base. The actual CRAM format supports richer encoding strategies, including reference-independent modes.

![Reference-based encoding stores alignment and substitutions.](reference-delta.svg)

<iframe src="compression-lab.html" title="Reference delta encoding experiment" sandbox="allow-scripts" loading="lazy" height="470"></iframe>

The experiment assumes a known alignment and shared reference. Its simplified bit counts are not measured compression ratios or a model of HealthOmics' proprietary codec. Quality scores, insertions, deletions and metadata also need representation.

## From objects to read sets

A generic object store exposes bytes and metadata. HealthOmics groups sequencing sources into read sets, supporting FASTQ, BAM, uBAM and CRAM. Aligned read sets require a reference genome. This abstraction provides a place to express provenance and manage related sequencing data.

![Object storage versus the read-set abstraction.](storage-abstraction.svg)

![Public sequence-store lifecycle: ingestion, active storage, archive and activation.](storage.svg)

## Gigabases rather than gigabytes

AWS charges for sequence-store capacity by the number of imported bases, not the physical byte count. One gigabase is one billion bases. Consequently, the customer does not have to choose the most compact representation to obtain the benefit of the service's managed compression.

The economic implication is interesting: improving the physical encoding can reduce the provider's storage footprint while keeping the customer's logical billing unit stable. This is an engineering inference, not a claim about AWS margins.

## Identity without identical bytes

Recompression can change the bytes of a file without changing the sequencing content. AWS documents a separate HealthOmics ETag for this reason. Its default MD5up family uses format-specific hashing: FASTQ uses the complete decompressed source, while BAM and CRAM use the alignment section represented in SAM. The exact rules matter: this is not a universal test of biological equivalence, nor a substitute for cryptographic authentication.

![Different compressed representations can preserve defined content identity.](semantic-identity.svg)

The storage contract is therefore about defined content integrity rather than byte-for-byte preservation. Clients requiring exact original files should retain those originals separately.

## Storage that changes with access patterns

HealthOmics automatically archives read sets after 30 days of inactivity. Archive access requires activation. The service can trade retrieval readiness for lower long-term storage costs and apply compression during transitions.

For a concrete economic example, AWS's pricing page describes 130 gigabases per individual, with illustrative Ireland rates of $0.005769 per gigabase-month active and $0.001154 archived. That is about $0.75 versus $0.15 per month for the same logical dataset, excluding requests and other charges. Rates vary by region and may change.

![Illustrative active and archive monthly storage costs.](storage-economics.svg)

## The distributed systems challenge

Compression consumes CPU, memory, network and storage bandwidth. A hypothetical background transformation system must balance queue age, input bytes, worker throughput and shared I/O capacity. It must also handle retries, validate content and avoid exposing partially transformed data. A possible design uses immutable staged outputs and an atomic metadata transition after verification, but this is a general design pattern, not a description of HealthOmics internals.

The lesson extends beyond genomics: choose a logical storage contract that preserves what customers actually need, then allow the physical representation to evolve. That flexibility is what makes domain-aware storage powerful.

## References

- [AWS HealthOmics storage](https://docs.aws.amazon.com/omics/latest/dev/sequence-stores.html)
- [Creating a sequence store](https://docs.aws.amazon.com/omics/latest/dev/create-sequence-store.html)
- [HealthOmics ETags and provenance](https://docs.aws.amazon.com/omics/latest/dev/etags-and-provenance.html)
- [AWS HealthOmics pricing](https://aws.amazon.com/healthomics/pricing/)
- [AWS storage cost optimization article](https://aws.amazon.com/blogs/industries/store-omics-data-cost-effectively-at-any-scale-with-aws-healthomics/)
- [SAM/BAM/CRAM format specifications](https://samtools.github.io/hts-specs/)
