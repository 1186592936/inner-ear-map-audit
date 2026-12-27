# Mapping-aware inner-ear foundation-model audit

This report separates mapping-resource visibility, vocabulary membership, sample/domain transfer and supervised adaptation.

## Required reporting fields

- mapping_resource and mapping_policy;
- gene-level, expression-weighted and stratified visibility;
- random-cell and whole-sample/domain results;
- frozen head and full-parameter adaptation separately.

## Decision boundary

No universal usable/unusable threshold is produced. Review the copied CSV tables and JSON warnings.

## Reproduction contract

Keep random-cell folds, whole-sample splits and directed domain transfers separate. Report biological sample/donor counts independently of cells and computational seeds. Pair every adaptation contrast on identical cells, labels and partitions.
