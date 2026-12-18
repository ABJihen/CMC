from openerp.osv import osv
from openerp.report import report_sxw

class comparative_report(report_sxw.rml_parse):

    def __init__(self, cr, uid, name, context):
        super(comparative_report, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'get_start_date': self._get_start_date,
            'get_end_date': self._get_end_date,
            'get_invoices': self._get_invoices,
            'get_state': self._get_state,
            'get_resident': self._get_resident,
            'get_total_pick': self._get_total_pick,

        })

    def _get_start_date(self, data):
        if data.get('form', False) and data['form'].get('date_from', False):
            return data['form']['date_from']
        return ''

    def _get_end_date(self, data):
        if data.get('form', False) and data['form'].get('date_to', False):
            return data['form']['date_to']
        return ''

    def _get_resident(self, data):
        if data.get('form', False) and data['form'].get('resident', False):
            return data['form']['resident']
        return ''

    def _get_state(self, data):
        if data.get('form', False) and data['form'].get('state_id', False):
            return data['form']['state_id']
        return ''

    def _get_invoices(self, data):
        domain = [('state','in',('open','paid')),('type','=','out_invoice')]
        if (self._get_start_date(data)):
            domain.append(('date_invoice','>=',self._get_start_date(data)))
        if (self._get_start_date(data)):
            domain.append(('date_invoice', '<=', self._get_end_date(data)))
        if (self._get_resident(data)):
            domain.append(('resident', '=', self._get_resident(data)))
        if (self._get_state(data)):
            domain.append(('state_id', '=', self._get_state(data)[0]))
        invoices_ids = self.pool.get('account.invoice').search(self.cr,self.uid,domain)
        invoices = self.pool.get('account.invoice').browse(self.cr, self.uid, invoices_ids)
        return invoices



    def _get_total_pick(self, inv):
        tot = 0.0
        if inv:
            for pick in inv.picking_ids:
                tot = tot + pick.amount_total
        return tot


class comparativeReport(osv.AbstractModel):
    _name = 'report.transit_cmc.comparative_report_template'
    _inherit = 'report.abstract_report'
    _template = 'transit_cmc.comparative_report_template'
    _wrapped_report_class = comparative_report