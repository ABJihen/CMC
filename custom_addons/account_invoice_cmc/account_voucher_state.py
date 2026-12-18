# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2010 Tiny SPRL (<http://tiny.be>).
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################

from openerp.osv import osv
from openerp import models, fields, api, _

class account_voucher_cancel(osv.osv_memory):
    """
    This wizard will cancel the all the selected invoices.
    If in the journal, the option allow cancelling entry is not selected then it will give warning message.
    """

    _name = "account.voucher.cancel"
    _description = "Cancel the Selected Vouchers"

    def cancel_voucher(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        self.pool.get('account.voucher').cancel_voucher(cr,uid,context['active_ids'])
        return {'type': 'ir.actions.act_window_close'}

account_voucher_cancel()



class res_partner_correct_account(osv.osv_memory):
    """
    This wizard will cancel the all the selected invoices.
    If in the journal, the option allow cancelling entry is not selected then it will give warning message.
    """

    _name = "res.partner.correct.account"
    _description = "Correct account the Selected partners"

    def correct_account(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        self.pool.get('res.partner').correct_account(cr,uid,context['active_ids'])
        return {'type': 'ir.actions.act_window_close'}

res_partner_correct_account()

class res_partner(models.Model):

    _inherit = "res.partner"
    _name = "res.partner"

    def correct_account(self, cr, uid, ids, context=None):


        #corriger account in invoice
        invoices= self.pool.get('account.invoice').search(cr,uid,[('partner_id','in',ids)])
        for inv in self.pool.get('account.invoice').browse(cr, uid, invoices, context=context):
            if (inv.type=='out_invoice' or inv.type=='out_refund') and inv.account_id!=inv.partner_id.property_account_receivable:
                inv.write({'account_id':inv.partner_id.property_account_receivable.id})
                for line in inv.move_id.line_id:
                    if line.account_id.type=='receivable' and line.account_id!=inv.partner_id.property_account_receivable:
                        reconcile=False
                        state=False
                        if line.reconcile_id:
                            reconcile=line.reconcile_id.id
                            line.write({'reconcile_id':False})
                        if line.move_id.state <>'draft':
                            state=line.move_id.state
                            line.move_id.write({'state':'draft'})

                        line.write({'account_id':inv.partner_id.property_account_receivable.id})

                        if reconcile:
                            line.write({'reconcile_id':reconcile})
                        if state:
                            line.move_id.write({'state':state})

            elif (inv.type=='in_invoice' or inv.type=='in_refund') and inv.account_id!=inv.partner_id.property_account_payable:
                inv.write({'account_id':inv.partner_id.property_account_payable.id})
                for line in inv.move_id.line_id:
                    if line.account_id.type=='payable' and line.account_id!=inv.partner_id.property_account_payable:
                        reconcile=False
                        state=False
                        if line.reconcile_id:
                            reconcile=line.reconcile_id.id
                            line.write({'reconcile_id':False})
                        if line.move_id.state <>'draft':
                            state=line.move_id.state
                            line.move_id.write({'state':'draft'})

                        line.write({'account_id':inv.partner_id.property_account_payable.id})

                        if reconcile:
                            line.write({'reconcile_id':reconcile})
                        if state:
                            line.move_id.write({'state':state})





        #corriger account in voucher
        vouchers= self.pool.get('account.voucher').search(cr,uid,[('partner_id','in',ids)])
        for voucher in self.pool.get('account.voucher').browse(cr, uid, vouchers, context=context):
            if voucher.type=='payment' or voucher.type=='purchase':
                values = {'account_id':voucher.partner_id.property_account_payable.id}
                self.pool.get('account.voucher.line').write(cr,uid,voucher.line_dr_ids.ids,values)
                self.pool.get('account.voucher.line').write(cr,uid,voucher.line_cr_ids.ids,values)
                for line in voucher.move_ids:
                    if line.account_id.type=='payable' and line.account_id!=voucher.partner_id.property_account_payable:
                        test=False
                        if line.reconcile_id:
                            test=True
                            reconcile=line.reconcile_id.id
                            line.write({'reconcile_id':False})

                        line.write(values)

                        if test:
                            line.write({'reconcile_id':reconcile})
            elif voucher.type=='receipt' or voucher.type=='sale':
                values = {'account_id':voucher.partner_id.property_account_receivable.id}
                self.pool.get('account.voucher.line').write(cr,uid,voucher.line_cr_ids.ids,values)
                self.pool.get('account.voucher.line').write(cr,uid,voucher.line_dr_ids.ids,values)
                for line in voucher.move_ids:
                    if line.account_id.type=='receivable' and line.account_id!=voucher.partner_id.property_account_receivable:
                        test=False
                        if line.reconcile_id:
                            test=True
                            reconcile=line.reconcile_id.id
                            line.write({'reconcile_id':False})

                        line.write(values)

                        if test:
                            line.write({'reconcile_id':reconcile})


        return True




# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
