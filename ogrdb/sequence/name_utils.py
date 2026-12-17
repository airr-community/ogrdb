# Copyright William Lees
#
# This source code, and any executable file compiled or derived from it, is governed by the European Union Public License v. 1.2,
# the English version of which is available here: https://perma.cc/DK5U-NDVE

"""Name-handling helpers for gene description sequence names.

Supports both IMGT-style names (IGHV1-69*01) and IUIS-style names
(IGHV:1:69:01). See GLOSSARY.md for the definition of each field.
"""

SEQUENCE_TYPES = ('V', 'D', 'J', 'C')


def _detect_sequence_type(sn):
    """Return the sequence type (V, D, J or C) for a name, or ''.

    The type character normally sits immediately after the locus (index 3).
    Some names insert a digit first (e.g. TRB1J1); in that case index 4 is
    checked instead, but only when index 3 is itself numeric.
    """
    if sn[3] in SEQUENCE_TYPES:
        return sn[3]
    if len(sn) > 4 and sn[3].isdigit() and sn[4] in SEQUENCE_TYPES:
        return sn[4]
    return ''


def parse_sequence_name(sequence_name):
    """Parse a sequence name into its component fields.

    Returns a dict with keys 'locus', 'sequence_type', 'gene_subgroup',
    'subgroup_designation' and 'allele_designation', or None if the name
    does not look like an IG or TR locus name.
    """
    sn = sequence_name
    if not sn or sn[:2] not in ('IG', 'TR'):
        return None

    fields = {
        'locus': sn[:3],
        'sequence_type': _detect_sequence_type(sn),
        'gene_subgroup': '',
        'subgroup_designation': '',
        'allele_designation': '',
    }

    if ':' in sn:
        # IUIS style: locus<type>:family:gene[:allele]
        parts = sn.split(':')
        fields['gene_subgroup'] = parts[1]
        if len(parts) > 2:
            fields['subgroup_designation'] = parts[2]
        if len(parts) > 3:
            fields['allele_designation'] = parts[3]
    elif '*' in sn:
        # IMGT style: gene<type><family>-<gene>*<allele>
        head, allele = sn.split('*', 1)
        fields['allele_designation'] = allele
        if '-' in head:
            hyphenated = head.split('-')
            fields['gene_subgroup'] = hyphenated[0][4:]
            fields['subgroup_designation'] = '-'.join(hyphenated[1:])
        else:
            fields['gene_subgroup'] = head[4:]
    else:
        # Plain IMGT-style name without an allele (e.g. IGHV1-69, TRB1J1)
        if '-' in sn:
            hyphenated = sn.split('-')
            fields['gene_subgroup'] = hyphenated[0][4:]
            fields['subgroup_designation'] = '-'.join(hyphenated[1:])
        else:
            fields['gene_subgroup'] = sn[4:]

    return fields


def is_iuis_style(sequence_name):
    """Return True if a sequence name follows IUIS nomenclature.

    IUIS names are colon-separated (e.g. IGHV:1:69:01), whereas IMGT-style
    names use the gene-asterisk form (IGHV1-69*01). See GLOSSARY.md.
    """
    sn = sequence_name or ''
    return ':' in sn and parse_sequence_name(sn) is not None


def apply_fake_allele(sequence_name, allele_designation=None):
    """Return a display name with a fake allele appended when no real allele
    designation is present, following the convention of the name's own
    nomenclature.

    - IMGT-style names: appends '*00' and rewrites '-' as '0-' where it would
      follow the locus letter (preserving historical behaviour).
    - IUIS-style names: appends ':00' when no real allele designation is
      present, and sets an empty subgroup field to '0'.

    An allele designation supplied as an argument suppresses the fake-allele
    append for IUIS-style names. Names already carrying an IUIS allele field
    are returned unchanged; historical IMGT-style behaviour appends '*00'
    unconditionally.
    """
    sn = sequence_name or ''
    if not is_iuis_style(sn):
        sn += '*00'
        if len(sn) > 4 and sn[4] == '-':
            sn = sn.replace('-', '0-')
    else:
        parts = sn.split(':')
        has_allele = bool(allele_designation) or (len(parts) >= 4 and parts[3] != '')
        if parts[1] == '':
            parts[1] = '0'
        if not has_allele:
            while len(parts) < 4:
                parts.append('')
            parts[3] = parts[3] or '00'
        sn = ':'.join(parts)
    return sn


def set_has_iuis_namings(gene_descriptions):
    """Return True if every gene description follows IUIS naming, per GLOSSARY.md.

    A set that supports this has all its sequences labelled in the IUIS style;
    it says nothing about whether IMGT-style names are also available. Any
    gap disqualifies the whole set.
    """
    gds = list(gene_descriptions or [])
    return bool(gds) and all(is_iuis_style(g.sequence_name) for g in gds)


def set_has_dual_namings(gene_descriptions):
    """Return True if every gene description follows IUIS naming AND has an
    IMGT-style name, per GLOSSARY.md.

    A strictly-eligible set supports downloads labelled in either style
    side by side. Any gap disqualifies the whole set.
    """
    return set_has_iuis_namings(gene_descriptions) \
        and all(bool(g.imgt_name) for g in list(gene_descriptions or []))


def strip_allele_from_name(sequence_name, allele_designation):
    """Return the gene-name part of sequence_name without its allele.

    If no allele designation is supplied, the full name is returned.
    The character immediately before the allele (usually '*') acts as the
    separator and is removed along with it.
    """
    if not sequence_name or not allele_designation:
        return sequence_name
    stripped = sequence_name.replace(allele_designation, '')[:-1]  # remove allele designation separator (usually '*')
    return stripped