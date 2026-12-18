# -*- coding: utf-8 -*-

import time
from openerp import models, fields, api, _
from openerp.exceptions import except_orm, Warning, RedirectWarning
import openerp.addons.decimal_precision as dp
import logging
from serial.rfc2217 import EL
_logger = logging.getLogger(__name__)

class account_voucher(models.Model):

    _inherit = "account.voucher"
    _name = "account.voucher"
    
    
    @api.one
    @api.depends('amount','currency_id','date','state')
    def _cal_company_currency_amount(self):
        for line in self.move_ids:
            if self.type=='receipt' and line.account_id.id == self.journal_id.default_debit_account_id.id:
                self.company_currency_amount = line.debit
            else:
                if self.type=='payment' and line.account_id.id == self.journal_id.default_credit_account_id.id and self.amount > 0:
                    #_logger.info("rec.journal_id.default_credit_account_id.id :%s",self.journal_id.default_credit_account_id.id)
                    self.company_currency_amount = line.credit
                    
                if self.type=='payment' and line.account_id.id == self.journal_id.default_credit_account_id.id and self.amount < 0:
                    #_logger.info("rec.journal_id.default_credit_account_id.id :%s",self.journal_id.default_credit_account_id.id)
                    self.company_currency_amount = line.debit
                
    @api.multi
    def cal_company_currency_amount(self):
        #_logger.info("_cal_company_currency_amount1")
        for rec in self:
            #_logger.info("rec.move_ids :%s",rec.type)
            for line in rec.move_ids:
                #_logger.info("line.account_id.id :%s",line.account_id.id)
                if rec.type=='receipt' and line.account_id.id == rec.journal_id.default_debit_account_id.id:
                    #_logger.info("rec.journal_id.default_debit_account_id.id :%s",rec.journal_id.default_debit_account_id.id)
                    rec.company_currency_amount = line.debit
                else:
                    if rec.type=='payment' and line.account_id.id == rec.journal_id.default_credit_account_id.id and rec.amount > 0:
                        #_logger.info("rec.journal_id.default_credit_account_id.id :%s",rec.journal_id.default_credit_account_id.id)
                        rec.company_currency_amount = line.credit
                    
                    if rec.type=='payment' and line.account_id.id == rec.journal_id.default_credit_account_id.id and rec.amount < 0:
                        #_logger.info("rec.journal_id.default_credit_account_id.id :%s",rec.journal_id.default_credit_account_id.id)
                        rec.company_currency_amount = line.debit

            _logger.info("rec.company_currency_amount :%s",rec.company_currency_amount)