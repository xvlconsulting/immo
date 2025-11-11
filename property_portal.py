from odoo.addons.portal.controllers.portal import CustomerPortal

from odoo.exceptions import AccessError, MissingError
from odoo.http import request
from odoo import fields, http, _
# from odoo.addons.portal.controllers.mail import _message_post_helper
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager, get_records_pager
from odoo.osv import expression
from datetime import datetime, date
from dateutil.relativedelta import relativedelta
import werkzeug



class CustomerPortal(CustomerPortal):
     
    @http.route(['/my/property_details', '/my/property_details/page/<int:page>'], type='http', auth="public", website=True)
    def portal_my_loan(self, page=1, date_begin=None, date_end=None, sortby=None, **kw):
        values = self._prepare_portal_layout_values()
        property_details_pool = request.env['property.property'].sudo()
        domain = [('parent_id','=',False),('property_purpose','=','sell')]
        domain_property_rent = [('parent_id','=',False),('property_purpose','=','rent')]
        property_details = property_details_pool.search(domain,  limit=self._items_per_page)
        property_details_rent = property_details_pool.search(domain_property_rent,  limit=self._items_per_page)
        print("property_details======",property_details)

        city_ids=request.env['property.city'].search([])
        
        values.update({
            'property_details': property_details.sudo(),
            'property_details_rent':property_details_rent.sudo(),
            'city_ids':city_ids.sudo(),
            'page_name': 'property_details_tree',   
            'default_url': '/my/property_details',
        })
        print("rent=============",property_details_rent)
        return request.render("dev_property_management.portal_my_property_details", values)

   

# sell Page view

    
    
    @http.route(['/my/property_sell_details', '/my/property_sell_details/page/<int:page>'], 
            type='http', auth="public", website=True)
    def portals_my_property_sell(self, page=1, date_begin=None, date_end=None, sortby=None, **kw):
        # Prepare portal layout values
        values = self._prepare_portal_layout_values()
        property_details_pool = request.env['property.property'].sudo()

        # Base domain for properties intended for sale
        domain = [('parent_id', '=', False), ('property_purpose', '=', 'sell')]

        # Apply city filter if provided
        selected_city = kw.get('city_id')
        if selected_city:
            domain.append(('city_id', '=', int(selected_city)))

        # Apply search query if provided
        search_query = kw.get('search_query')
        if search_query:
            domain += [('name', 'ilike', search_query)]

        # Count total properties and paginate results
        total_properties = property_details_pool.search_count(domain)
        pager = request.website.pager(
            url="/my/property_sell_details",
            total=total_properties,
            page=page,
            step=self._items_per_page,
            url_args={'city_id': selected_city, 'search_query': search_query}
        )
        property_details = property_details_pool.search(
            domain, limit=self._items_per_page, offset=pager['offset']
        )

        # Retrieve all cities for the dropdown
        city_ids = request.env['property.city'].search([])

        # Update the template values
        values.update({
            'property_details': property_details,
            'city_ids': city_ids,
            'pager': pager,
            'selected_city': int(selected_city) if selected_city else None,
            'search_query': search_query,
            'page_name': 'property_details_tree',
            'default_url': '/my/property_sell_details',
        })

        return request.render("dev_property_management.portal_sell_property_details", values)




# Rent Page View


    @http.route(['/my/property_rent_details', '/my/property_rent_details/page/<int:page>'], 
            type='http', auth="public", website=True)
    def portals_my_property_rent(self, page=1, date_begin=None, date_end=None, sortby=None, **kw):
        # Prepare portal layout values
        values = self._prepare_portal_layout_values()
        property_details_pool = request.env['property.property'].sudo()

        # Base domain for properties intended for rent
        domain = [('parent_id', '=', False), ('property_purpose', '=', 'rent')]

        # Apply city filter if provided
        selected_city = kw.get('city_id')
        if selected_city:
            domain.append(('city_id', '=', int(selected_city)))

        # Apply search query if provided
        search_query = kw.get('search_query')
        if search_query:
            domain += [('name', 'ilike', search_query)]

        # Count total properties and paginate results
        total_properties_rent = property_details_pool.search_count(domain)
        pager = request.website.pager(
            url="/my/property_rent_details",
            total=total_properties_rent,
            page=page,
            step=self._items_per_page,
            url_args={'city_id': selected_city, 'search_query': search_query}
        )
        property_details_rent = property_details_pool.search(
            domain, limit=self._items_per_page, offset=pager['offset']
        )

        # Retrieve all cities for the dropdown
        city_ids = request.env['property.city'].search([])

        # Update the template values
        values.update({
            'property_details_rent': property_details_rent,
            'city_ids': city_ids,
            'pager': pager,
            'selected_city': int(selected_city) if selected_city else None,
            'search_query': search_query,
            'page_name': 'property_details_tree',
            'default_url': '/my/property_rent_details',
        })

        return request.render("dev_property_management.portal_rent_property_details", values)



    # Commercial Page View

   
    @http.route(['/my/property_Commercial_details', '/my/property_Commercial_details/page/<int:page>'], 
            type='http', auth="public", website=True)
    def portals_my_commercial(self, page=1, date_begin=None, date_end=None, sortby=None, **kw):
        
        values = self._prepare_portal_layout_values()
        property_details_pool = request.env['property.property'].sudo()

        # Base domain for commercial properties
        domain = [('parent_id', '=', False), ('property_type', '=', 'commercial')]

        # Apply city filter if provided
        selected_city = kw.get('city_id')
        if selected_city:
            domain.append(('city_id', '=', int(selected_city)))

        # Apply search query if provided
        search_query = kw.get('search_query')
        if search_query:
            domain += [('name', 'ilike', search_query)]

        # Property purpose filter (default to "sell")
        property_purpose = kw.get('property_purpose', 'sell')
        if property_purpose:
            domain.append(('property_purpose', '=', property_purpose))

        # Count total properties and paginate results
        total_properties = property_details_pool.search_count(domain)
        pager = request.website.pager(
            url="/my/property_Commercial_details",
            total=total_properties,
            page=page,
            step=self._items_per_page,
            url_args={'city_id': selected_city, 'search_query': search_query, 'property_purpose': property_purpose}
        )
        property_details = property_details_pool.search(
            domain, limit=self._items_per_page, offset=pager['offset']
        )

        # Retrieve all cities for the dropdown
        city_ids = request.env['property.city'].search([])

        # Update the template values
        values.update({
            'property_details': property_details,
            'city_ids': city_ids,
            'pager': pager,
            'selected_city': int(selected_city) if selected_city else None,
            'search_query': search_query,
            'selected_property_purpose': property_purpose,
            'page_name': 'property_details_tree',
            'default_url': '/my/property_Commercial_details',
        })

        return request.render("dev_property_management.portal_Commercial_property_details", values)

    # Residential page view

    @http.route(['/my/property_residential_details', '/my/property_residential_details/page/<int:page>'], 
                type='http', auth="public", website=True)
    def portals_my_residential(self, page=1, date_begin=None, date_end=None, sortby=None, **kw):
        
        values = self._prepare_portal_layout_values()
        property_details_pool = request.env['property.property'].sudo()
        
        # Base domain for residential properties
        domain = [('parent_id', '=', False), ('property_type', '=', 'residential')]
        
        # Apply city filter if provided
        selected_city = kw.get('city_id')
        if selected_city:
            domain.append(('city_id', '=', int(selected_city)))

        search_query = kw.get('search_query')
        if search_query:
            domain += ['|', ('name', 'ilike', search_query), ('flat_type_id.name', 'ilike', search_query)]

        property_purpose = kw.get('property_purpose', 'sell')  # Default to "Sell"
        if property_purpose:
            domain.append(('property_purpose', '=', property_purpose))
        
        # Count total properties and paginate results
        total_properties = property_details_pool.search_count(domain)
        pager = request.website.pager(
            url="/my/property_residential_details",
            total=total_properties,
            page=page,
            step=self._items_per_page,
            url_args={'city_id': selected_city, 'search_query': search_query,'property_purpose': property_purpose}
        )
        property_details = property_details_pool.search(
            domain, limit=self._items_per_page, offset=pager['offset']
        )
        
        # Retrieve all cities for the dropdown
        city_ids = request.env['property.city'].search([])
        
        # Update the template values
        values.update({
            'property_details': property_details,
            'city_ids': city_ids,
            'pager': pager,
            'selected_city': int(selected_city) if selected_city else None,
            'search_query': search_query,
            'selected_property_purpose': property_purpose,
            'page_name': 'property_details_tree',
            'default_url': '/my/property_residential_details',
        })
        
        return request.render("dev_property_management.portal_residential_property_details", values)

    # Industrial page view

    @http.route(['/my/property_industrial_details', '/my/property_industrial_details/page/<int:page>'], 
            type='http', auth="public", website=True)
    def portals_my_industrial(self, page=1, date_begin=None, date_end=None, sortby=None, **kw):
        
        values = self._prepare_portal_layout_values()
        property_details_pool = request.env['property.property'].sudo()
        
        domain = [('parent_id', '=', False), ('property_type', '=', 'industrial')]

        # Apply city filter if provided
        selected_city = kw.get('city_id')
        if selected_city:
            domain.append(('city_id', '=', int(selected_city)))

        # Apply search query if provided
        search_query = kw.get('search_query')
        if search_query:
            domain += [('name', 'ilike', search_query)]

        # Property purpose filter (default to "sell")
        property_purpose = kw.get('property_purpose', 'sell')
        if property_purpose:
            domain.append(('property_purpose', '=', property_purpose))

        # Count total properties and paginate results
        total_properties = property_details_pool.search_count(domain)
        pager = request.website.pager(
            url="/my/property_industrial_details",
            total=total_properties,
            page=page,
            step=self._items_per_page,
            url_args={'city_id': selected_city, 'search_query': search_query, 'property_purpose': property_purpose}
        )
        property_details = property_details_pool.search(
            domain, limit=self._items_per_page, offset=pager['offset']
        )

        # Retrieve all cities for the dropdown
        city_ids = request.env['property.city'].search([])

        # Update the template values
        values.update({
            'property_details': property_details,
            'city_ids': city_ids,
            'pager': pager,
            'selected_city': int(selected_city) if selected_city else None,
            'search_query': search_query,
            'selected_property_purpose': property_purpose,
            'page_name': 'property_details_tree',
            'default_url': '/my/property_industrial_details',
        })

        return request.render("dev_property_management.portal_industrial_property_details", values)


#   Land(Plot) page view

   
    @http.route(['/my/property_land_details', '/my/property_land_details/page/<int:page>'], 
            type='http', auth="public", website=True)
    def portals_my_property_land(self, page=1, date_begin=None, date_end=None, sortby=None, **kw):
        # Prepare portal layout values
        values = self._prepare_portal_layout_values()
        property_details_pool = request.env['property.property'].sudo()

        # Base domain for land properties
        domain = [('parent_id', '=', False), ('property_type', '=', 'land')]

        # Apply city filter if provided
        selected_city = kw.get('city_id')
        if selected_city:
            domain.append(('city_id', '=', int(selected_city)))

        # Apply search query if provided
        search_query = kw.get('search_query')
        if search_query:
            domain += [('name', 'ilike', search_query)]

        property_purpose = kw.get('property_purpose', 'sell')
        if property_purpose:
            domain.append(('property_purpose', '=', property_purpose))

        # Count total properties and paginate results
        total_properties_land = property_details_pool.search_count(domain)
        pager = request.website.pager(
            url="/my/property_land_details",
            total=total_properties_land,
            page=page,
            step=self._items_per_page,
            url_args={'city_id': selected_city, 'search_query': search_query,'property_purpose': property_purpose}
        )
        property_details_land = property_details_pool.search(
            domain, limit=self._items_per_page, offset=pager['offset']
        )

        
        # Retrieve all cities for the dropdown
        city_ids = request.env['property.city'].search([])
        
       

        # Update the template values
        values.update({
            'property_details': property_details_land,
            'city_ids': city_ids,
            'pager': pager,
            'selected_city': int(selected_city) if selected_city else None,
            'search_query': search_query,
            'selected_property_purpose': property_purpose,
            'page_name': 'property_details_tree',
            'default_url': '/my/property_land_details',
        })

        return request.render("dev_property_management.portal_land_property_details", values)


#      VIEW PACKAGES

    @http.route(['/my/property_details/<int:property_id>/view'], type='http', auth="public", methods=['POST'], website=True)
    def my_property_details(self,property_id, access_token=None, **post):
        try:
            property_sudo = self._document_check_access('property.property', property_id, access_token=access_token).sudo()
            print("=======property_sudo======",property_sudo)
        except (AccessError, MissingError):
            return request.redirect('/my')
        
        suggested_property_pool = request.env['property.property'].sudo()
        suggested_property_details = suggested_property_pool.search([('property_purpose','=',property_sudo.property_purpose),('parent_id','=',False),('id','!=',property_sudo.id)],  limit=2)
        print()
            

        image_list = []
        if property_sudo.property_image_ids:
            chunks = [image_list[i:i + 2] for i in range(0, len(property_sudo.property_image_ids), 2)]
            limit = 0
            chunk = 0
            for image in property_sudo.property_image_ids:
                if limit == 2:
                    limit = 0 
                    chunk += 1
                chunks[chunk].append(image.datas)
                limit += 1
           
            image_list = chunks

        def get_floor_plan_images(self, property_sudo):
            image_list = []
            if property_sudo.floor_plan_image_ids:
                chunks = [image_list[i:i + 2] for i in range(0, len(property_sudo.floor_plan_image_ids), 2)]
                limit = 0
                chunk = 0
                for image in property_sudo.floor_plan_image_ids:
                    if limit == 2:
                        limit = 0
                        chunk += 1
                    chunks[chunk].append(image.datas)
                    limit += 1
                image_list = chunks
            return image_list

        
       

#    	print("=pkg_ids========",values)
        values = self._prepare_portal_layout_values()
        values.update({
            'property_id': property_sudo,
            'image_list': image_list,
            'image_floor_list': get_floor_plan_images(self, property_sudo),
            'suggested_property_details': suggested_property_details.sudo(),

            
    	})
        print('=====values=====',values)
        return request.render('dev_property_management.website_all_property_details', values)
#    	

#    	
    @http.route(['/my/property_registration/<int:property_id>/thank_you'], type='http', auth="public", methods=['POST'], website=True)
    def customer_registration(self, property_id, access_token=None, **post):
        cr, uid, context, pool = request.cr, request.uid, request.context, request.env
		
#    	package_id = request.env['package.ttm'].browse(int(post['package_id']))

#    	lead_name = "Enquiry of " + post['name'] + " for " + pkg_id.package_id.name

        lead_id = pool['crm.lead'].sudo().create({
            'name':  post['name'],
            'contact_name':post['name'],
            'email_from': post['email'],
            'mobile': post['mobile'],
            'property_id': property_id,
##            'location_id':location_id,
#            'number_of_adults': post['Adults'],
#            'number_of_child': post['Child'],
#            'tour_planning_date': post['tour_planning_date'],
            'type': 'lead'
    	})
        print("lead_id========",lead_id)
        return request.render('dev_property_management.website_property_thank_you',{'dev_company':lead_id.company_id,'reference_number':lead_id.number})
    	 	
    	
    	
    	
    	
    	
