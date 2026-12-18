
import time
from openerp import models, fields, api, _


class account_invoice(models.Model):
    _inherit = "account.invoice"

    def xls_export(self, cr, uid, ids, context=None):
        data = self.read(cr, uid, ids[0], context=context)
        datas = {
            'report_id': (data.get('report_id') and
                          data['report_id'][0] or None),
            'report_name': (data.get('report_id') and
                            data['report_id'][1] or None),
            'report_design': (data.get('report_xml_id') and
                              data['report_xml_id'][1] or None),
            'ids': context.get('active_ids', []),
            'model': 'account.invoice',
            'form': data,
        }

        return {
                    'type': 'ir.actions.report.xml',
                    'report_name': 'instanceXLS',
                    'datas': datas,
                }
