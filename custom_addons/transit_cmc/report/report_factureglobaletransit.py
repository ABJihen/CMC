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

import time
from openerp.osv import osv
from openerp.report import report_sxw
from openerp.tools.translate import _
from openerp.tools import amount_to_text
from openerp.tools.amount_to_text import amount_to_text_fr

class facture_globale_transit(report_sxw.rml_parse):
           
    def __init__(self, cr, uid, name, context):
        super(facture_globale_transit, self).__init__(cr, uid, name, context=context)
        self.localcontext.update( {
            'lines': self.lines,
            'get_start_date':self._get_start_date,
            'get_end_date':self._get_end_date,
            'get_state_id':self._get_state_id,
            'get_state':self._get_state,
            'get_resident':self._get_resident,
            'get_invoice_id': self._get_invoice_id,
            'total_eur': self.total_eur,
            'total_tnd': self.total_tnd,
            'total_remise':self.total_remise,
            'get_devise':self.get_devise,
            'amount_to_text_fr':amount_to_text_fr,
            'nb_colis':self.nb_colis,
            'poids':self.poids,
            'get_categ_name':self.get_categ_name,
            'get_code_ngp':self.get_code_ngp,
        })

    
    def _get_start_date(self, data):
        if self._get_invoice_id(data):
            return self._get_invoice_id(data).date_invoice
        else :
            if data.get('form', False) and data['form'].get('date_from', False):
                return data['form']['date_from']
        return ''


    def _get_end_date(self, data):
        if self._get_invoice_id(data):
            return self._get_invoice_id(data).date_invoice
        else :
            if data.get('form', False) and data['form'].get('date_to', False):
                return data['form']['date_to']
        return ''
    
    def _get_state_id(self, data):
        if self._get_invoice_id(data):
            return self._get_invoice_id(data).partner_id.state_id
        else :
            if data.get('form', False) and data['form'].get('state_id', False):
                return data['form']['state_id'][0]
        return ''

    def _get_invoice_id(self, data):
        if data.get('form', False) and data['form'].get('invoice_id', False):
            invoice = self.pool.get('account.invoice').browse(self.cr, self.uid,data['form']['invoice_id'][0])
            return invoice
        return False

    def _get_state(self, data):
        if self._get_invoice_id(data):
            return self._get_invoice_id(data).partner_id.state_id.name
        else :
            if data.get('form', False) and data['form'].get('state_id', False):
                state= self.pool.get('res.country.state').browse(self.cr,self.uid,data['form']['state_id'][0]).name
                return state
        return ''

    def _get_resident(self, data):
        if self._get_invoice_id(data):
            return self._get_invoice_id(data).partner_id.resident
        else:
            if data.get('form', False) and data['form'].get('resident', False):
                return data['form']['resident']
        return ''
    

    def get_devise(self,data):
        if self._get_invoice_id(data):
            return self._get_invoice_id(data).sale_rate
        else:
            if self._get_state_id(data):
                self.cr.execute( "select sum(account_invoice.cc_amount_total) from account_invoice,res_partner where account_invoice.partner_id = res_partner.id and res_partner.resident = %s and res_partner.state_id = %s and account_invoice.id in (select distinct(stock_picking.invoice_id) from stock_picking, account_invoice where stock_picking.type_declaration='fin_mois' and stock_picking.invoice_id= account_invoice.id and account_invoice.date_invoice>= %s and account_invoice.date_invoice<= %s and account_invoice.type='out_invoice' and (account_invoice.state='open' or account_invoice.state='paid'))",(self._get_resident(data),self._get_state_id(data),self._get_start_date(data),self._get_end_date(data))),
                res_1 = float(self.cr.fetchone()[0] or 0.0)
                self.cr.execute( "select sum(account_invoice.amount_total) from account_invoice,res_partner where account_invoice.partner_id = res_partner.id and res_partner.resident = %s and res_partner.state_id = %s and account_invoice.id in (select distinct(stock_picking.invoice_id) from stock_picking, account_invoice where stock_picking.type_declaration='fin_mois' and stock_picking.invoice_id= account_invoice.id and account_invoice.date_invoice>= %s and account_invoice.date_invoice<= %s and account_invoice.type='out_invoice' and (account_invoice.state='open' or account_invoice.state='paid'))",(self._get_resident(data),self._get_state_id(data),self._get_start_date(data),self._get_end_date(data))),
                res_2 = float(self.cr.fetchone()[0] or 0.0)
            else:
                self.cr.execute( "select sum(account_invoice.cc_amount_total) from account_invoice,res_partner where account_invoice.partner_id = res_partner.id and res_partner.resident = %s and account_invoice.id in (select distinct(stock_picking.invoice_id) from stock_picking, account_invoice where stock_picking.type_declaration='fin_mois' and stock_picking.invoice_id= account_invoice.id and account_invoice.date_invoice>= %s and account_invoice.date_invoice<= %s and account_invoice.type='out_invoice' and (account_invoice.state='open' or account_invoice.state='paid'))",(self._get_resident(data),self._get_start_date(data),self._get_end_date(data))),
                res_1 = float(self.cr.fetchone()[0] or 0.0)
                self.cr.execute( "select sum(account_invoice.amount_total) from account_invoice,res_partner where account_invoice.partner_id = res_partner.id and res_partner.resident = %s  and account_invoice.id in (select distinct(stock_picking.invoice_id) from stock_picking, account_invoice where stock_picking.type_declaration='fin_mois' and stock_picking.invoice_id= account_invoice.id and account_invoice.date_invoice>= %s and account_invoice.date_invoice<= %s and account_invoice.type='out_invoice' and (account_invoice.state='open' or account_invoice.state='paid'))",(self._get_resident(data),self._get_start_date(data),self._get_end_date(data))),
                res_2 = float(self.cr.fetchone()[0] or 0.0)
            return (res_1/res_2)
   
    def lines(self, data):
        if self._get_invoice_id(data):
            self.cr.execute("SELECT sum(account_invoice_line.quantity),product_category.name, sum(account_invoice_line.price_subtotal * account_invoice.sale_rate),product_category.id,product_category.colis,product_category.poids,sum(account_invoice_line.price_subtotal),product_template.code_ngp,code_ngp.name FROM account_invoice_line,account_invoice,product_product,product_template,product_category LEFT JOIN code_ngp ON (code_ngp.categ_id=product_category.id) WHERE account_invoice.id = account_invoice_line.invoice_id AND account_invoice_line.product_id = product_product.id AND product_product.product_tmpl_id = product_template.id AND product_template.categ_id = product_category.id AND account_invoice.id = %s GROUP BY product_category.name,product_category.id,product_category.colis,product_category.poids,product_template.code_ngp,code_ngp.name ORDER BY product_template.code_ngp",
                            (self._get_invoice_id(data).id,))

        else:
            if self._get_state_id(data):
                self.cr.execute( "select sum(account_invoice_line.quantity),product_category.name,  "
                                 "sum(account_invoice_line.price_subtotal*(account_invoice.sale_rate)),"
                                 " product_category.id,product_category.colis,product_category.poids,  sum(account_invoice_line.price_subtotal), product_template.code_ngp, code_ngp.name "
                                 "from account_invoice_line,account_invoice,res_partner,product_product,product_template,product_category left join code_ngp on (code_ngp.categ_id=product_category.id) "
                                 "where  account_invoice.id = account_invoice_line.invoice_id "
                                 "and account_invoice_line.product_id = product_product.id and product_product.product_tmpl_id = product_template.id "
                                 "and product_template.categ_id = product_category.id and account_invoice_line.partner_id = res_partner.id "
                                 "and res_partner.resident = %s and res_partner.state_id = %s "
                                 "and account_invoice.id in (select distinct(stock_picking.invoice_id) "
                                 "from stock_picking, account_invoice where stock_picking.type_declaration='fin_mois' "
                                 "and stock_picking.invoice_id= account_invoice.id and account_invoice.date_invoice>= %s "
                                 "and account_invoice.date_invoice<= %s and account_invoice.type='out_invoice' "
                                 "and (account_invoice.state='open' or account_invoice.state='paid')) "
                                 "group by product_category.name, product_category.id,product_category.colis,product_category.poids,product_template.code_ngp,code_ngp.name order by product_template.code_ngp ",(self._get_resident(data),self._get_state_id(data),self._get_start_date(data),self._get_end_date(data))),
            else:
                self.cr.execute( "select sum(account_invoice_line.quantity),product_category.name,"
                                 "sum(account_invoice_line.price_subtotal*(account_invoice.sale_rate)),"
                                 " product_category.id,product_category.colis,product_category.poids,  sum(account_invoice_line.price_subtotal),product_template.code_ngp, code_ngp.name "
                                 "from account_invoice_line,account_invoice,res_partner,product_product,product_template,product_category left join code_ngp on (code_ngp.categ_id=product_category.id) "
                                 "where  account_invoice.id = account_invoice_line.invoice_id and account_invoice_line.product_id = product_product.id"
                                 " and product_product.product_tmpl_id = product_template.id "
                                 "and product_template.categ_id = product_category.id and account_invoice_line.partner_id = res_partner.id"
                                 " and res_partner.resident = %s  and account_invoice.id in (select distinct(stock_picking.invoice_id) "
                                 "from stock_picking, account_invoice where stock_picking.type_declaration='fin_mois'"
                                 " and stock_picking.invoice_id= account_invoice.id and account_invoice.date_invoice>= %s"
                                 " and account_invoice.date_invoice<= %s and account_invoice.type='out_invoice' "
                                 "and (account_invoice.state='open' or account_invoice.state='paid')) "
                                 "group by product_category.name, product_category.id,product_category.colis,product_category.poids,product_template.code_ngp,code_ngp.name order by product_template.code_ngp",(self._get_resident(data),self._get_start_date(data),self._get_end_date(data))),
        return self.cr.fetchall()
    
    def total_eur(self, data):
        if self._get_invoice_id(data):
            return self._get_invoice_id(data).amount_total
        else:
            if self._get_state_id(data):
                self.cr.execute( "select sum(account_invoice.amount_total) from account_invoice,res_partner where account_invoice.partner_id = res_partner.id and res_partner.resident = %s and res_partner.state_id = %s and account_invoice.id in (select distinct(stock_picking.invoice_id) from stock_picking, account_invoice where stock_picking.type_declaration='fin_mois' and stock_picking.invoice_id= account_invoice.id and account_invoice.date_invoice>= %s and account_invoice.date_invoice<= %s and account_invoice.type='out_invoice' and (account_invoice.state='open' or account_invoice.state='paid'))",(self._get_resident(data),self._get_state_id(data),self._get_start_date(data),self._get_end_date(data))),
                res = float(self.cr.fetchone()[0] or 0.0)
            else:
                self.cr.execute( "select sum(account_invoice.amount_total) from account_invoice,res_partner where account_invoice.partner_id = res_partner.id and res_partner.resident = %s  and account_invoice.id in (select distinct(stock_picking.invoice_id) from stock_picking, account_invoice where stock_picking.type_declaration='fin_mois' and stock_picking.invoice_id= account_invoice.id and account_invoice.date_invoice>= %s and account_invoice.date_invoice<= %s and account_invoice.type='out_invoice' and (account_invoice.state='open' or account_invoice.state='paid'))",(self._get_resident(data),self._get_start_date(data),self._get_end_date(data))),
                res = float(self.cr.fetchone()[0] or 0.0)
            return res
    
    def total_tnd(self, data):
        if self._get_invoice_id(data):
            return self._get_invoice_id(data).cc_amount_total
        else:
            if self._get_state_id(data):
                self.cr.execute( "select sum(account_invoice.cc_amount_total) from account_invoice,res_partner where account_invoice.partner_id = res_partner.id and res_partner.resident = %s and res_partner.state_id = %s and account_invoice.id in (select distinct(stock_picking.invoice_id) from stock_picking, account_invoice where stock_picking.type_declaration='fin_mois' and stock_picking.invoice_id= account_invoice.id and account_invoice.date_invoice>= %s and account_invoice.date_invoice<= %s and account_invoice.type='out_invoice' and (account_invoice.state='open' or account_invoice.state='paid'))",(self._get_resident(data),self._get_state_id(data),self._get_start_date(data),self._get_end_date(data))),
                res = float(self.cr.fetchone()[0] or 0.0)
            else:
                self.cr.execute( "select sum(account_invoice.cc_amount_total) from account_invoice,res_partner where account_invoice.partner_id = res_partner.id and res_partner.resident = %s and account_invoice.id in (select distinct(stock_picking.invoice_id) from stock_picking, account_invoice where stock_picking.type_declaration='fin_mois' and stock_picking.invoice_id= account_invoice.id and account_invoice.date_invoice>= %s and account_invoice.date_invoice<= %s and account_invoice.type='out_invoice' and (account_invoice.state='open' or account_invoice.state='paid'))",(self._get_resident(data),self._get_start_date(data),self._get_end_date(data))),
                res = float(self.cr.fetchone()[0] or 0.0)
            return res
    
    def total_remise(self, data):
        if self._get_invoice_id(data):
            self.cr.execute(
                "select sum((account_invoice_line.quantity * account_invoice_line.discount * (account_invoice_line.price_unit*(account_invoice.sale_rate)))/100) "
                "from account_invoice_line,account_invoice where  account_invoice.id = account_invoice_line.invoice_id   "                 
                " AND account_invoice.id = %s ",
                (self._get_invoice_id(data).id,))

        else:
            if self._get_state_id(data):
                if data['form']['resident'] == 'R' :
                    self.cr.execute( "select sum((account_invoice_line.quantity * account_invoice_line.discount * (account_invoice_line.price_unit*(account_invoice.sale_rate)))/100) from account_invoice_line,account_invoice,res_partner where  account_invoice.id = account_invoice_line.invoice_id   and account_invoice_line.partner_id = res_partner.id and res_partner.resident = %s and res_partner.state_id = %s and account_invoice.id in (select distinct(stock_picking.invoice_id) from stock_picking, account_invoice where stock_picking.type_declaration='fin_mois' and stock_picking.invoice_id= account_invoice.id and account_invoice.date_invoice>= %s and account_invoice.date_invoice<= %s and account_invoice.type='out_invoice' and (account_invoice.state='open' or account_invoice.state='paid'))",(self._get_resident(data),self._get_state_id(data),self._get_start_date(data),self._get_end_date(data))),
                else :
                    self.cr.execute( "select sum((account_invoice_line.quantity * account_invoice_line.discount * account_invoice_line.price_unit)/100) from account_invoice_line,account_invoice,res_partner where  account_invoice.id = account_invoice_line.invoice_id   and account_invoice_line.partner_id = res_partner.id and res_partner.resident = %s and res_partner.state_id = %s and account_invoice.id in (select distinct(stock_picking.invoice_id) from stock_picking, account_invoice where stock_picking.type_declaration='fin_mois' and stock_picking.invoice_id= account_invoice.id and account_invoice.date_invoice>= %s and account_invoice.date_invoice<= %s and account_invoice.type='out_invoice' and (account_invoice.state='open' or account_invoice.state='paid'))",(self._get_resident(data),self._get_state_id(data),self._get_start_date(data),self._get_end_date(data))),

            else:
                if data['form']['resident'] == 'R' :
                    self.cr.execute( "select sum((account_invoice_line.quantity * account_invoice_line.discount * (account_invoice_line.price_unit*(account_invoice.sale_rate)))/100) from account_invoice_line,account_invoice,res_partner where  account_invoice.id = account_invoice_line.invoice_id   and account_invoice_line.partner_id = res_partner.id and res_partner.resident = %s and account_invoice.id in (select distinct(stock_picking.invoice_id) from stock_picking, account_invoice where stock_picking.type_declaration='fin_mois' and stock_picking.invoice_id= account_invoice.id and account_invoice.date_invoice>= %s and account_invoice.date_invoice<= %s and account_invoice.type='out_invoice' and (account_invoice.state='open' or account_invoice.state='paid'))",(self._get_resident(data),self._get_start_date(data),self._get_end_date(data))),
                else :
                    self.cr.execute( "select sum((account_invoice_line.quantity * account_invoice_line.discount * account_invoice_line.price_unit)/100) from account_invoice_line,account_invoice,res_partner where  account_invoice.id = account_invoice_line.invoice_id   and account_invoice_line.partner_id = res_partner.id and res_partner.resident = %s and account_invoice.id in (select distinct(stock_picking.invoice_id) from stock_picking, account_invoice where stock_picking.type_declaration='fin_mois' and stock_picking.invoice_id= account_invoice.id and account_invoice.date_invoice>= %s and account_invoice.date_invoice<= %s and account_invoice.type='out_invoice' and (account_invoice.state='open' or account_invoice.state='paid'))",(self._get_resident(data),self._get_start_date(data),self._get_end_date(data))),
        res = float(self.cr.fetchone()[0] or 0.0)
        return res
     

    def nb_colis(self,data):
        if self._get_invoice_id(data):
            invoice_id = self._get_invoice_id(data)
            if invoice_id.nb_colis:
                nb_colis = invoice_id.nb_colis
            else:
                nb_colis = invoice_id.nb_colis_calculated
            total = nb_colis
        else:
            invoice_obj = self.pool.get('account.invoice')
            if self._get_state_id(data):
                sqlstr="""select account_invoice.id as invoice_id from account_invoice,res_partner where account_invoice.partner_id = res_partner.id
                and res_partner.resident = %s and res_partner.state_id = %s
                and account_invoice.id in (select distinct(stock_picking.invoice_id) from stock_picking, account_invoice where stock_picking.type_declaration='fin_mois' and stock_picking.invoice_id= account_invoice.id and account_invoice.date_invoice>=%s and account_invoice.date_invoice<=%s and account_invoice.type='out_invoice' and (account_invoice.state='open' or account_invoice.state='paid'))
                """
                self.cr.execute(sqlstr,(self._get_resident(data),self._get_state_id(data),self._get_start_date(data),self._get_end_date(data)))
            else:
                sqlstr="""select account_invoice.id as invoice_id from account_invoice,res_partner where account_invoice.partner_id = res_partner.id
                and res_partner.resident = %s and account_invoice.id in (select distinct(stock_picking.invoice_id) from stock_picking, account_invoice where stock_picking.type_declaration='fin_mois' and stock_picking.invoice_id= account_invoice.id and account_invoice.date_invoice>=%s and account_invoice.date_invoice<=%s and account_invoice.type='out_invoice' and (account_invoice.state='open' or account_invoice.state='paid'))
                """
                self.cr.execute(sqlstr,(self._get_resident(data),self._get_start_date(data),self._get_end_date(data)))
            total=0
            for r in self.cr.fetchall():
                invoice_id=invoice_obj.browse(self.cr, self.uid,r[0],context=data['form']['used_context'])
                if invoice_id.nb_colis:
                    nb_colis=  invoice_id.nb_colis
                else:
                    nb_colis=invoice_id.nb_colis_calculated
                total=total+nb_colis
        return total

    def poids(self,data):
        if self._get_invoice_id(data):
            invoice_id = self._get_invoice_id(data)
            if invoice_id.poids_brut:
                poids = invoice_id.poids_brut
            else:
                poids = invoice_id.poids_brut_calculated
            total = poids
        else:
            invoice_obj = self.pool.get('account.invoice')
            if self._get_state_id(data):
                sqlstr="""select account_invoice.id as invoice_id from account_invoice,res_partner where account_invoice.partner_id = res_partner.id
                and res_partner.resident = %s and res_partner.state_id = %s
                and account_invoice.id in (select distinct(stock_picking.invoice_id) from stock_picking, account_invoice where stock_picking.type_declaration='fin_mois' and stock_picking.invoice_id= account_invoice.id and account_invoice.date_invoice>=%s and account_invoice.date_invoice<=%s and account_invoice.type='out_invoice' and (account_invoice.state='open' or account_invoice.state='paid'))
                """
                self.cr.execute(sqlstr,(self._get_resident(data),self._get_state_id(data),self._get_start_date(data),self._get_end_date(data)))
            else:
                sqlstr="""select account_invoice.id as invoice_id from account_invoice,res_partner where account_invoice.partner_id = res_partner.id
                and res_partner.resident = %s and account_invoice.id in (select distinct(stock_picking.invoice_id) from stock_picking, account_invoice where stock_picking.type_declaration='fin_mois' and stock_picking.invoice_id= account_invoice.id and account_invoice.date_invoice>=%s and account_invoice.date_invoice<=%s and account_invoice.type='out_invoice' and (account_invoice.state='open' or account_invoice.state='paid'))
                """
                self.cr.execute(sqlstr,(self._get_resident(data),self._get_start_date(data),self._get_end_date(data)))
            total=0
            for r in self.cr.fetchall():
                invoice_id=invoice_obj.browse(self.cr, self.uid,r[0],context=data['form']['used_context'])
                if invoice_id.poids_brut :
                    poids=invoice_id.poids_brut
                else:
                    poids=invoice_id.poids_brut_calculated
                total=total+poids
        return total
    
    def get_categ_name(self, categ_id): 
        categ=self.pool.get('product.category').browse(self.cr, self.uid, categ_id)
        complete_name=categ.complete_name
        return complete_name
    def get_code_ngp(self, categ_id):  
        categ=self.pool.get('product.category').browse(self.cr, self.uid, categ_id)
        code_ngp=categ.code_ngp
        if(not code_ngp and categ.parent_id):
            code_ngp=categ.parent_id.code_ngp
            if(not code_ngp and categ.parent_id.parent_id):
                code_ngp=categ.parent_id.parent_id.code_ngp
                if(not code_ngp and categ.parent_id.parent_id.parent_id):
                    code_ngp=categ.parent_id.parent_id.parent_id.code_ngp
                    if(not code_ngp and categ.parent_id.parent_id.parent_id.parent_id):
                        code_ngp=categ.parent_id.parent_id.parent_id.parent_id.code_ngp
                        if(not code_ngp and categ.parent_id.parent_id.parent_id.parent_id.parent_id):
                            code_ngp=categ.parent_id.parent_id.parent_id.parent_id.parent_id.code_ngp
        return code_ngp  

class report_facture_globale_transit(osv.AbstractModel):
    _name = 'report.transit_cmc.report_factureglobaletransit'
    _inherit = 'report.abstract_report'
    _template = 'transit_cmc.report_factureglobaletransit'
    _wrapped_report_class = facture_globale_transit
  
