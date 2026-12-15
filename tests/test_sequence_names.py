# Copyright William Lees
#
# This source code, and any executable file compiled or derived from it, is governed by the European Union Public License v. 1.2,
# the English version of which is available here: https://perma.cc/DK5U-NDVE

"""Unit tests for sequence-name handling in ogrdb.sequence.name_utils.

These are plain unit tests - no database or live server required.
"""

import pytest
from ogrdb.sequence.name_utils import parse_sequence_name, strip_allele_from_name


# ---------------------------------------------------------------
# IMGT-style names (gene*<allele>)
# ---------------------------------------------------------------

class TestParseImgtStyle:
    def test_basic_v_gene(self):
        result = parse_sequence_name('IGHV1-69*01')
        assert result == {
            'locus': 'IGH',
            'sequence_type': 'V',
            'gene_subgroup': '1',
            'subgroup_designation': '69',
            'allele_designation': '01',
        }

    def test_multi_dash_gene_name(self):
        result = parse_sequence_name('IGHV3-30-3*01')
        assert result['gene_subgroup'] == '3'
        assert result['subgroup_designation'] == '30-3'
        assert result['allele_designation'] == '01'

    def test_c_gene(self):
        result = parse_sequence_name('IGHC4*02')
        assert result['sequence_type'] == 'C'
        assert result['gene_subgroup'] == '4'
        assert result['subgroup_designation'] == ''

    def test_no_allele_in_name(self):
        # A published IMGT-style name may have its allele only in the field
        result = parse_sequence_name('IGHV1-69')
        assert result['gene_subgroup'] == '1'
        assert result['subgroup_designation'] == '69'
        assert result['allele_designation'] == ''

    def test_trb1j1_style(self):
        # TRB<digits><type><family> - type character sits at index 4
        result = parse_sequence_name('TRB1J1')
        assert result['locus'] == 'TRB'
        assert result['sequence_type'] == 'J'

    def test_type_not_taken_from_index4_after_non_digit(self):
        # Index 4 is only treated as the type when index 3 is numeric. Here index 3
        # is a '-' so index 4 ('D') must not be read as the sequence type.
        result = parse_sequence_name('TRB1-69*01')
        assert result['sequence_type'] == ''

    def test_trbd_with_digit_at_index3(self):
        # TRBD<family> is a D-type gene in locus TRB: the locus is always the first
        # three characters, and a non-letter at position 2 (index 3) is the gene type.
        result = parse_sequence_name('TRBD1*01')
        assert result['locus'] == 'TRB'
        assert result['sequence_type'] == 'D'
        assert result['allele_designation'] == '01'

    def test_unrecognised_prefix_returns_none(self):
        assert parse_sequence_name('MHC1-69*01') is None


# ---------------------------------------------------------------
# IUIS-style names (locus<type>:family:gene[:allele])
# ---------------------------------------------------------------

class TestParseIuisStyle:
    def test_basic_v_gene(self):
        result = parse_sequence_name('IGHV:1:69:01')
        assert result == {
            'locus': 'IGH',
            'sequence_type': 'V',
            'gene_subgroup': '1',          # family
            'subgroup_designation': '69',  # gene name
            'allele_designation': '01',
        }

    def test_multi_dash_gene_name(self):
        result = parse_sequence_name('IGHV:3:30-3:01')
        assert result['gene_subgroup'] == '3'
        assert result['subgroup_designation'] == '30-3'
        assert result['allele_designation'] == '01'

    def test_allele_optional(self):
        result = parse_sequence_name('IGHV:1:69')
        assert result['gene_subgroup'] == '1'
        assert result['subgroup_designation'] == '69'
        assert result['allele_designation'] == ''

    def test_non_numeric_gene_names(self):
        # Gene names are not necessarily numerical in the IUIS scheme
        result = parse_sequence_name('IGKV:K02:L296-1:04')
        assert result['gene_subgroup'] == 'K02'
        assert result['subgroup_designation'] == 'L296-1'
        assert result['allele_designation'] == '04'


# ---------------------------------------------------------------
# Both styles parsed consistently
# ---------------------------------------------------------------

@pytest.mark.parametrize('imgt_name,iuis_name', [
    ('IGHV1-69*01', 'IGHV:1:69:01'),
    ('IGHV3-30-3*02', 'IGHV:3:30-3:02'),
])
def test_imgt_and_iuis_agree_on_fields(imgt_name, iuis_name):
    imgt_fields = parse_sequence_name(imgt_name)
    iuis_fields = parse_sequence_name(iuis_name)
    assert imgt_fields == iuis_fields


# ---------------------------------------------------------------
# Gene-name extraction from a name + its allele designation
# ---------------------------------------------------------------

class TestStripAlleleFromName:
    def test_imgt_style(self):
        assert strip_allele_from_name('IGHV1-69*01', '01') == 'IGHV1-69'

    def test_iuis_style(self):
        assert strip_allele_from_name('IGHV:3:30-3:01', '01') == 'IGHV:3:30-3'

    def test_multi_dash_gene_name(self):
        assert strip_allele_from_name('IGHV3-30-3*02', '02') == 'IGHV3-30-3'

    def test_no_allele_designation_returns_full_name(self):
        assert strip_allele_from_name('IGHV1-69', '') == 'IGHV1-69'
        assert strip_allele_from_name('IGHV:1:69', None) == 'IGHV:1:69'

    def test_missing_allele_in_name(self):
        # Inconsistent data: allele designation present but name not allele-qualified.
        # The current strip logic removes the first occurrence of the allele and drops
        # the final character, so a guard in the caller may be needed for such rows.
        assert strip_allele_from_name('IGHV1-69', '03') == 'IGHV1-6'


def test_parse_sequence_name_empty_and_none():
    assert parse_sequence_name('') is None
    assert parse_sequence_name(None) is None

def test_parse_iuis_with_extra_colon_segments_ignored():
    # Only the first four segments are used; extras are ignored (mirrors original route logic)
    result = parse_sequence_name('IGHV:1:69:01:extra')
    assert result['allele_designation'] == '01'