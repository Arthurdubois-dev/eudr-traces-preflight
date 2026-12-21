# eudr-traces-preflight

Zero-dependency Python CLI to pre-validate **WGS84 / CRS84 GeoJSON** files against **EU Deforestation Regulation (EUDR) & TRACES NT** geometry rules before submission.

## Common TRACES NT Rejection Errors Caught Locally
- Explicit crs header objects prohibited by RFC 7946
- Clockwise exterior polygon ring winding (must be Counter-Clockwise)
- Self-intersecting polygon vertices (bowtie geometries from handheld GPS exports)
- Missing 6-decimal WGS84 coordinate precision
- >4 hectare threshold verification (Polygon vs. Point eligibility)

## Quick Start

    python eudr_preflight.py your_supplier_plots.geojson

## Batch Repair & Audit-Ready Due Diligence Dossiers
Need automated topology repair, self-intersection removal, and signed PDF compliance certificates for >20 supplier plots?
- **Batch Repair & PDF Certificate (-):** Contact arthurdubois.work@gmail.com for fast batch processing via Wise (EUR/USD) or Lemon Squeezy.
