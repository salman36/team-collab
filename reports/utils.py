import os
from django.http import HttpResponse, FileResponse, HttpResponseNotFound
import csv
from datetime import datetime
from xhtml2pdf import pisa
from django.template.loader import get_template

def export_to_csv(queryset , report_name="voice_report"):    
    # Generate timestamped file name
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_name = f"{report_name}_{timestamp}.csv"
    file_path = os.path.join("exports/"+report_name, file_name)
    os.makedirs(os.path.dirname(file_path), exist_ok=True)

    # Create and save CSV file
    with open(file_path, mode="w", newline="") as file:
        writer = csv.writer(file)
        # Write CSV headers (assumes queryset is a Django model)
        if queryset.exists():
            writer.writerow([field.name for field in queryset.model._meta.fields])

        # Write data rows
        for obj in queryset:
            writer.writerow([getattr(obj, field.name) for field in queryset.model._meta.fields])
    # Return file response directly
    return FileResponse(open(file_path, 'rb'), content_type='text/csv', as_attachment=True, filename=file_name)


def export_to_pdf_xhtml2pdf(queryset, report_name="voice_report" , reportTitle = "Voice Report"):
    # In your view function
    fields = [field.name for field in queryset.model._meta.fields]
    data_rows = [[getattr(obj, field) for field in fields] for obj in queryset]

    context = {
        "report_name": reportTitle,
        "fields": fields,
        "data_rows": data_rows,
    }

    template = get_template("pdf_template.html")
    html_content = template.render(context)

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="{report_name}.pdf"'

    # Generate PDF
    pisa_status = pisa.CreatePDF(html_content, dest=response)
    if pisa_status.err:
        return HttpResponse("We had some errors generating your PDF")
    
    return response