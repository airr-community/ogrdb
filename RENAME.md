- Make a maintenace route that, for each GeneDescription that is not Superceded:
  if GeneDescription.imgt_name is set and non-blank:
  - Appends the contents of GeneDescription.imgt_name to GeneDescription.alt_names if it is not listed there already
  - Sets GeneDescription.imgt_name to ''
...done

- Review all places '*' is used to identify alleles
...done

- Check everything will work if the allele name is in new IUIS format - including germline set generation and download and the api
...done

- add warning and additional option to download_germline_set for human sets in newstyle IUIS format

Hardcode Human germline sets so that:
- if any sets have non-blank iuis_permanent_identifiers:
  - Make a separate table of germline sets underneat the current ones
  - That table should list just the ones containing non-blank IUIS permanent identifiers
  - It should allow download of those sets in 'legacy format' using IMGT-style names

- When an administrator logs in, display an error mnessage in flash() if there are any germline sets that have IUIS permanent identifiers for some sequences but not for others
Build a framework that runs a check once every 24 hours.
- The check should identify any germline sets that have IUIS permanent identifiers for some sequences but not for others and trigger the appropriate flash() message for administrators.

- It should be easily extensibly to other types of consistency checks in the future