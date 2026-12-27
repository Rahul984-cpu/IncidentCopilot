from pathlib import Path

GUIDES = {
    "array-length": "Compare incoming and serialized item counts at the boundary. Inspect serializer limits.",
    "region-routing": "Compare the tenant region with the routing table. Record whether a route was selected.",
    "duplicate-delivery": "Group deliveries by retry key. Compare unique invoices with the number of attempts.",
    "billing-join": "Compare tenant counts before and after joining profiles. Inspect rows with a null profile.",
    "timezone": "Convert the sample timestamp to UTC before assigning its reporting date.",
    "quota": "Compare the configured quota string with the accepted request count.",
    "null-fields": "Exercise the importer with a missing optional value and capture the exception type.",
    "serialization": "Measure payload lengths before and after parsing. Compare the original and emitted bytes.",
    "currency": "Check the currency's minor-unit convention before applying a decimal scale.",
    "pagination": "Compare IDs across adjacent pages and inspect the offset and ordering."
}


def seed():
    folder = Path(__file__).parent / "guides"
    folder.mkdir(exist_ok=True)
    for name, guide in GUIDES.items():
        (folder / (name + ".md")).write_text("# " + name.replace("-", " ").title() + "\n\n" + guide + "\n")


if __name__ == "__main__":
    seed()
