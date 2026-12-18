# -*- coding: utf-8 -*-
import time
from openerp.osv import osv
from openerp.report import report_sxw

class account_voucher(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context):
        super(account_voucher, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
        })

class report_supplier_payment_slip(osv.AbstractModel):
    _name = 'report.supplier_payment_slip.report_supplierpaymentslip'
    _inherit = 'report.abstract_report'
    _template = 'supplier_payment_slip.report_supplierpaymentslip'
    _wrapped_report_class = account_voucher
