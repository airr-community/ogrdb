## Sequence names in the GeneDescription object

Sequence names are in two parts: a gene name and an allele name.
The gene name is subdivided into a family (also known as a subgroup) and a gene within that family. 
The gene name is preceded by the locus (IGH, IGK, ..), and the gene type (V, D, J, C)

OGRDB supports two styles of nomencature: the IMGT style and the IUIS style.

IMGT-style names have the form IGHV1-69*01. Here:
 - locus is IGH
 - gene type is V
 - family is 1
 - gene is 69
 - allele is 01

There can be more than one dash, for example in IGHV3-30-3*01. Here, the family is 3 and the gene is 30-3.  

IUIS names have the form IGHV:1:69:01, or IGHV:3:30-3:01. Here colons separate the elements. The gene name is not necessarily numerical in the IUIS scheme.

In the GeneDescription object: 
 - sequence_name is the name of the sequence as used within OGRDB. This will either follow IUIS or IMGT nomenclature. All sequences within a particular species and locus should follow one consistent style.
 - Where sequence_name follows IUIS nomenclature, imgt_name will hold the corresponding IMGT-style name for the sequence, if there is one. Where sequence_name  follows IMGT nomenclature, imgt_name will be blank.
 - alt_names is a comma-separated list of alternative names for the sequence, if any.

 - locus is the locus in which the sequence is found
 - sequence_type is the type of the sequence (V, D, J, C)
 - gene_subgroup is the subgroup (family) of the gene
 - subgroup_designation is the gene name
 - allele_designation is the allele
 These fields should be consistent with the name provided in sequence_name.

 where a particular element, such as the allele, is required, it should always be determined from the correspponding attribute and not by parsing the sequence_name.

At the level of a whole Germline Set:
 - A set *supports IUIS naming* when every GeneDescription's sequence_name follows IUIS nomenclature.
 - A set has *dual naming* (or is *dual-naming eligible*) when it supports IUIS naming and every GeneDescription also has an IMGT-style name in imgt_name. Only dual-naming sets offer side-by-side downloads in both naming styles.

