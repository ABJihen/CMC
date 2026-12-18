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

class suivi_etat(report_sxw.rml_parse):
    def __init__(self, cr, uid, name, context):
        super(suivi_etat, self).__init__(cr, uid, name, context=context)
        self.localcontext.update({
            'time': time,
            'opportunite':self.opportunite,
            'opportunitebis' : self.opportunitebis,
            'article':self.article,
            'articlebis' : self.articlebis,
            'fournisseur':self.fournisseur,
            'fournisseurbis' : self.fournisseurbis,
            'client':self.client,
            'clientbis' : self.clientbis,
            'cmd':self.cmd,
            'cmdbis' : self.cmdbis,
            'cmd_vente':self.cmd_vente,
            'cmd_ventebis' : self.cmd_ventebis,
            'facture_fr':self.facture_fr,
            'facture_frbis' : self.facture_frbis,
            'facture_clt':self.facture_clt,
            'facture_cltbis' : self.facture_cltbis,
            'bon_reception':self.bon_reception,
            'bon_receptionbis' : self.bon_receptionbis,
            'bon_livraison':self.bon_livraison,
            'bon_livraisonbis' : self.bon_livraisonbis,
            'regl':self.regl,
            'reglbis' : self.reglbis,
            'sale':self.sale,
            'salebis' : self.salebis,
            'declaration':self.declaration,
            'declarationbis' : self.declarationbis,
            'voiture':self.voiture,
            'voiturebis' : self.voiturebis,
            'niveau_essence':self.niveau_essence,
            'niveau_essencebis' : self.niveau_essencebis,
            'creation_article':self.creation_article,
            'creation_cmd':self.creation_cmd,
            'creation_regl':self.creation_regl,
            'creation_sale':self.creation_sale,
            'get_start_date':self._get_start_date,
            'get_end_date':self._get_end_date,
            'creation_client':self.creation_client,
            'devis':self.devis,
            'devisbis':self.devisbis,
        })
        
    def _get_start_date(self, data):
        if data.get('form', False) and data['form'].get('date_from', False):
            return data['form']['date_from']
        return ''


    def _get_end_date(self, data):
        if data.get('form', False) and data['form'].get('date_to', False):
            return data['form']['date_to']
        return ''  
        

    def opportunite(self,data):  
        self.cr.execute("select count(crm_lead.id) from crm_lead where crm_lead.create_date < %s ",(self._get_start_date(data),)),
        res = float(self.cr.fetchone()[0] or 0.0)
        return res 
    def opportunitebis(self,data):  
       self.cr.execute("select count(crm_lead.id) from crm_lead where crm_lead.create_date >= %s and crm_lead.create_date <= %s ",(self._get_start_date(data),self._get_end_date(data))),
       res = float(self.cr.fetchone()[0] or 0.0)
       return res
    
    def article(self,data):  
        self.cr.execute("select count(product_product.id) from product_product where product_product.active= 'TRUE' and  product_product.create_date < %s ",(self._get_start_date(data),)),
        res = float(self.cr.fetchone()[0] or 0.0)
        return res 
    def articlebis(self,data):  
       self.cr.execute("select count(product_product.id) from product_product where product_product.active= 'TRUE' and product_product.create_date >= %s and product_product.create_date <= %s ",(self._get_start_date(data),self._get_end_date(data))),
       res = float(self.cr.fetchone()[0] or 0.0)
       return res
   
    def fournisseur(self,data):  
        self.cr.execute("select count(res_partner.id) from res_partner where res_partner.supplier='TRUE' and res_partner.active='TRUE' and res_partner.create_date < %s ",(self._get_start_date(data),)),
        res = float(self.cr.fetchone()[0] or 0.0)
        return res 
    def fournisseurbis(self,data):  
       self.cr.execute("select count(res_partner.id) from res_partner where res_partner.supplier='TRUE' and res_partner.active='TRUE'  and res_partner.create_date >= %s and res_partner.create_date <= %s ",(self._get_start_date(data),self._get_end_date(data))),
       res = float(self.cr.fetchone()[0] or 0.0)
       return res
   
    def client(self,data):  
        self.cr.execute("select count(res_partner.id) from res_partner where res_partner.customer='TRUE' and res_partner.active='TRUE' and res_partner.create_date < %s ",(self._get_start_date(data),)),
        res = float(self.cr.fetchone()[0] or 0.0)
        return res 
    def clientbis(self,data):  
       self.cr.execute("select count(res_partner.id) from res_partner where res_partner.customer='TRUE' and res_partner.active='TRUE' and res_partner.create_date >= %s and res_partner.create_date <= %s ",(self._get_start_date(data),self._get_end_date(data))),
       res = float(self.cr.fetchone()[0] or 0.0)
       return res
   
    def cmd(self,data):  
        self.cr.execute("select count(purchase_order.id) from purchase_order where purchase_order.state in ('done', 'approved','except_invoice') and purchase_order.create_date< %s ",(self._get_start_date(data),)),
        res = float(self.cr.fetchone()[0] or 0.0)
        return res 
    def cmdbis(self,data):  
       self.cr.execute("select count(purchase_order.id) from purchase_order where purchase_order.state IN ('done', 'approved','cancel','except_invoice') and purchase_order.create_date >= %s and purchase_order.create_date <= %s ",(self._get_start_date(data),self._get_end_date(data))),
       res = float(self.cr.fetchone()[0] or 0.0)
       return res
   
    def cmd_vente(self,data):  
        self.cr.execute("select count(sale_order.id) from sale_order where (sale_order.state = 'done') and sale_order.create_date < %s ",(self._get_start_date(data),)),
        res = float(self.cr.fetchone()[0] or 0.0)
        return res 
    def cmd_ventebis(self,data):  
       self.cr.execute("select count(sale_order.id) from sale_order where (sale_order.state = 'done') and sale_order.create_date >= %s and sale_order.create_date <= %s ",(self._get_start_date(data),self._get_end_date(data))),
       res = float(self.cr.fetchone()[0] or 0.0)
       return res
   
    def facture_fr(self,data):  
        self.cr.execute("select count(account_invoice.id) from account_invoice where account_invoice.type = 'in_invoice' and account_invoice.state != 'cancel' and account_invoice.create_date < %s ",(self._get_start_date(data),)),
        res = float(self.cr.fetchone()[0] or 0.0)
        return res 
    def facture_frbis(self,data):  
       self.cr.execute("select count(account_invoice.id) from account_invoice where account_invoice.type = 'in_invoice' and account_invoice.state != 'cancel' and account_invoice.create_date >= %s and account_invoice.create_date <= %s ",(self._get_start_date(data),self._get_end_date(data))),
       res = float(self.cr.fetchone()[0] or 0.0)
       return res
   
    def facture_clt(self,data):  
        self.cr.execute("select count(account_invoice.id) from account_invoice where account_invoice.type = 'out_invoice' and account_invoice.state != 'cancel' and  account_invoice.create_date < %s ",(self._get_start_date(data),)),
        res = float(self.cr.fetchone()[0] or 0.0)
        return res 
    def facture_cltbis(self,data):  
       self.cr.execute("select count(account_invoice.id) from account_invoice where account_invoice.type = 'out_invoice' and account_invoice.state != 'cancel' and account_invoice.create_date >= %s and account_invoice.create_date <= %s ",(self._get_start_date(data),self._get_end_date(data))),
       res = float(self.cr.fetchone()[0] or 0.0)
       return res
   
    def bon_reception(self,data):  
        self.cr.execute("select count(stock_picking.id) from stock_picking, stock_picking_type  where stock_picking_type.code='incoming' and stock_picking.picking_type_id = stock_picking_type.id and stock_picking.state='done' and stock_picking.date_done < %s ",(self._get_start_date(data),)),
        res = float(self.cr.fetchone()[0] or 0.0)
        return res 
    def bon_receptionbis(self,data):  
       self.cr.execute("select count(stock_picking.id) from stock_picking, stock_picking_type  where stock_picking_type.code='incoming' and stock_picking.picking_type_id = stock_picking_type.id and stock_picking.state='done' and stock_picking.date_done >= %s and stock_picking.date_done <= %s ",(self._get_start_date(data),self._get_end_date(data))),
       res = float(self.cr.fetchone()[0] or 0.0)
       return res
   
    def bon_livraison(self,data):  
        self.cr.execute("select count(stock_picking.id) from stock_picking, stock_picking_type  where stock_picking_type.code='outgoing' and stock_picking.picking_type_id = stock_picking_type.id and stock_picking.state='done' and stock_picking.date_done < %s ",(self._get_start_date(data),)),
        res = float(self.cr.fetchone()[0] or 0.0)
        return res 
    def bon_livraisonbis(self,data):  
       self.cr.execute("select count(stock_picking.id) from stock_picking, stock_picking_type  where stock_picking_type.code='outgoing' and stock_picking.picking_type_id = stock_picking_type.id and stock_picking.state='done' and stock_picking.date_done >= %s and stock_picking.date_done <= %s ",(self._get_start_date(data),self._get_end_date(data))),
       res = float(self.cr.fetchone()[0] or 0.0)
       return res
   
    def regl(self,data):  
        self.cr.execute("select count(account_voucher.id) from account_voucher where account_voucher.type='receipt' and account_voucher.state IN ('posted','confirmed','replaced','returned','unpaid') and account_voucher.create_date < %s ",(self._get_start_date(data),)),
        res = float(self.cr.fetchone()[0] or 0.0)
        return res 
    def reglbis(self,data):  
       self.cr.execute("select count(account_voucher.id) from account_voucher where account_voucher.type='receipt' and account_voucher.state IN ('posted','confirmed','replaced','returned','unpaid') and account_voucher.create_date >= %s and account_voucher.create_date <= %s ",(self._get_start_date(data),self._get_end_date(data))),
       res = float(self.cr.fetchone()[0] or 0.0)
       return res
   
    def sale(self,data):  
        self.cr.execute("select count(account_voucher.id) from account_voucher where account_voucher.type='sale' and account_voucher.state in ('posted') and account_voucher.create_date < %s ",(self._get_start_date(data),)),
        res = float(self.cr.fetchone()[0] or 0.0)
        return res 
    def salebis(self,data):  
       self.cr.execute("select count(account_voucher.id) from account_voucher where account_voucher.type='sale' and account_voucher.state in ('posted') and account_voucher.create_date >= %s and account_voucher.create_date <= %s ",(self._get_start_date(data),self._get_end_date(data))),
       res = float(self.cr.fetchone()[0] or 0.0)
       return res
   
    def declaration(self,data):  
        self.cr.execute("select count(declaration.id) from declaration where declaration.create_date < %s ",(self._get_start_date(data),)),
        res = float(self.cr.fetchone()[0] or 0.0)
        return res 
    def declarationbis(self,data):  
       self.cr.execute("select count(declaration.id) from declaration  where declaration.create_date >= %s and declaration.create_date <= %s ",(self._get_start_date(data),self._get_end_date(data))),
       res = float(self.cr.fetchone()[0] or 0.0)
       return res
    
   
    def voiture(self,data):         
        module=self.pool.get('ir.module.module')
        module_ids=module.search(self.cr,self.uid,[('name','=','fleet')])
        if module_ids:
	    for modl in module.browse(self.cr,self.uid,module_ids):
	        if modl.state=="uninstalled":
		    res=0
                else:
                    self.cr.execute("select count(fleet_vehicle.id) from fleet_vehicle where fleet_vehicle.create_date < %s ",(self._get_start_date(data),)),
                    res = float(self.cr.fetchone()[0] or 0.0)
        return res 
    def voiturebis(self,data):  
        module=self.pool.get('ir.module.module')
        module_ids=module.search(self.cr,self.uid,[('name','=','fleet')])
        if module_ids:
	    for modl in module.browse(self.cr,self.uid,module_ids):
	        if modl.state=="uninstalled":
		    res=0
	        else:
                    self.cr.execute("select count(fleet_vehicle.id) from fleet_vehicle  where fleet_vehicle.create_date >= %s and fleet_vehicle.create_date <= %s ",(self._get_start_date(data),self._get_end_date(data))),
                    res = float(self.cr.fetchone()[0] or 0.0)
        return res
   
    def niveau_essence(self,data):  
        module=self.pool.get('ir.module.module')
        module_ids=module.search(self.cr,self.uid,[('name','=','fleet')])
        if module_ids:
	    for modl in module.browse(self.cr,self.uid,module_ids):
	        if modl.state=="uninstalled":
		    res=0
                else:
                    self.cr.execute("select count(fleet_vehicle_log_fuel.id) from fleet_vehicle_log_fuel where fleet_vehicle_log_fuel.create_date < %s ",(self._get_start_date(data),)),
                    res = float(self.cr.fetchone()[0] or 0.0)
        return res 
    def niveau_essencebis(self,data):  
        module=self.pool.get('ir.module.module')
        module_ids=module.search(self.cr,self.uid,[('name','=','fleet')])
        if module_ids:
	    for modl in module.browse(self.cr,self.uid,module_ids):
	        if modl.state=="uninstalled":
		    res=0
                else:
                    self.cr.execute("select count(fleet_vehicle_log_fuel.id) from fleet_vehicle_log_fuel  where fleet_vehicle_log_fuel.create_date >= %s and fleet_vehicle_log_fuel.create_date <= %s ",(self._get_start_date(data),self._get_end_date(data))),
                    res = float(self.cr.fetchone()[0] or 0.0)
        return res
     
    def creation_article(self,data):  
       res={}
       self.cr.execute("select count(product_product.id),res_partner.name from res_partner,res_users, product_product where res_users.partner_id=res_partner.id and product_product.create_uid=res_users.id  and product_product.create_date >= %s and product_product.create_date <= %s  group by res_partner.name",(self._get_start_date(data),self._get_end_date(data))),
       res= self.cr.fetchall()
       return res
   
    def creation_cmd(self,data):  
       res={}
       self.cr.execute("select count(sale_order.id),res_partner.name from res_partner,res_users, sale_order where res_users.partner_id=res_partner.id and sale_order.create_uid=res_users.id  and (sale_order.state = 'progress' or sale_order.state = 'done') and sale_order.create_date >= %s and sale_order.create_date <= %s  group by res_partner.name",(self._get_start_date(data),self._get_end_date(data))),
       res= self.cr.fetchall()
       return res
   
    def creation_regl(self,data):  
       res={}
       self.cr.execute("select count(account_voucher.id),res_partner.name from res_partner,res_users, account_voucher where res_users.partner_id=res_partner.id and account_voucher.create_uid=res_users.id  and account_voucher.type='receipt' and account_voucher.state in ('posted','confirmed','replaced','returned','unpaid') and account_voucher.create_date >= %s and account_voucher.create_date <= %s  group by res_partner.name",(self._get_start_date(data),self._get_end_date(data))),
       res= self.cr.fetchall()
       return res
   
    def creation_sale(self,data):  
       res={}
       self.cr.execute("select count(account_voucher.id),res_partner.name from res_partner,res_users, account_voucher where res_users.partner_id=res_partner.id and account_voucher.create_uid=res_users.id  and account_voucher.type='sale' and account_voucher.state in ('posted','draft') and account_voucher.create_date >= %s and account_voucher.create_date <= %s  group by res_partner.name",(self._get_start_date(data),self._get_end_date(data))),
       res= self.cr.fetchall()
       return res
    
    def creation_client(self,data):  
       res={}
       self.cr.execute("select count(res_partner.id),res_partner.name from res_partner,res_users  where res_users.partner_id=res_partner.id and res_partner.create_uid=res_users.id  and res_partner.create_date >= %s and res_partner.create_date <= %s  group by res_partner.name",(self._get_start_date(data),self._get_end_date(data))),
       res= self.cr.fetchall()
       return res
    def devis(self,data):  
        self.cr.execute("select count(sale_order.id) from sale_order, res_users, res_groups, res_groups_users_rel where sale_order.state in ('draft','confirmed','sent') and sale_order.create_uid = res_users.id and res_groups.name = 'commerciaux' and res_groups_users_rel.uid=res_users.id and res_groups_users_rel.gid= res_groups.id and sale_order.create_date < %s ",(self._get_start_date(data),)),
        res = float(self.cr.fetchone()[0] or 0.0)
        return res 
    def devisbis(self,data):  
       self.cr.execute("select count(sale_order.id) from sale_order, res_users, res_groups, res_groups_users_rel where sale_order.state in ('draft','confirmed','sent') and sale_order.create_uid = res_users.id and res_groups.name = 'commerciaux' and res_groups_users_rel.uid=res_users.id and res_groups_users_rel.gid= res_groups.id and sale_order.create_date >= %s and sale_order.create_date <= %s ",(self._get_start_date(data),self._get_end_date(data))),
       res = float(self.cr.fetchone()[0] or 0.0)
       return res 

class report_suivi_etat(osv.AbstractModel):
    _name = 'report.report_qweb_board.report_suivietat'
    _inherit = 'report.abstract_report'
    _template = 'report_qweb_board.report_suivietat'
    _wrapped_report_class = suivi_etat
