function search_coupon(){
    value=document.getElementById("serch_code_value").value
    if(value==''){
        coupon_message_reset(1,"Please Enter the code")
        return
    }
    coupon_message_reset(0,0)
    var page = new FormData();
    page.append('value',value)
    page.append('DIR',0)
    var xhr = new XMLHttpRequest();
    xhr.open('POST', '/basket/coupon/', true);
    var csrftoken = getCookie('csrftoken');
    xhr.setRequestHeader('X-CSRFToken', csrftoken);
    xhr.onload = function() {
        if (xhr.status == 200) {
            var response = JSON.parse(xhr.responseText);
            Mode=response['Mode']
            if(Mode==0){
                coupon_message_reset(1,"Invalid Code")
                return
            }
            else if(Mode==2){
                coupon_report=[{
                    'Mode':2,
                    'Message':response['Message']
                }]
            }
            else{
                coupon_report=[{
                    'Mode':1,
                    'Message':response['Message']
                }]
            }
            check_product(response['Coupon_id'],response['Product_id'],coupon_report,out_box)
        } else {
            console.error('Error add project');
        }
        };
        xhr.send(page);
}

function search_code(Mode){
    object=document.getElementById("search_body")
    if(Mode==0){
        coupon_message_reset(0,0)
        object.style.display="flex"
    }
    else{
        object.style.display="none"
        document.getElementById("serch_code_value").value=''
    }
}

function getCookie(name) {
    var cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        var cookies = document.cookie.split(';');
        for (var i = 0; i < cookies.length; i++) {
            var cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}


function coupon_message_reset(Mode,Message){
    out_box=document.getElementById("coupon_message")
    if(Mode==0){
        out_box.innerHTML=""
        out_box.style.padding=0
    }else{
        out_box.innerHTML=Message
        out_box.style.padding="10px"
    }
}

function usercheck(Mode,CheckOnly,url,backetid){

    if(Mode==0){
    var user = new FormData();
    var xhr = new XMLHttpRequest();
        xhr.open('POST', '/basket/usercheck/', true);
        var csrftoken = getCookie('csrftoken');
        xhr.setRequestHeader('X-CSRFToken', csrftoken);
        xhr.onload = function() {
            if (xhr.status == 200) {
                var response = JSON.parse(xhr.responseText);
                // alert(response.Check)
                if(response.Check==0){
                    if(CheckOnly){
                        checkOut(url,backetid)
                    }else{
                        search_code(Mode)
                    }
                }else{
                    window.location="../../accounts/login/";
                }
            } else {
                console.error('Error add project');
            }
            };
            xhr.send(user);
        }else{
            search_code(Mode);
        }
}

function checkOut(url,basketid){
    if(!confirm("Are you sure you want to checkout!?")){
        return
    }
    window.location.href=url+"?basketid="+basketid;
}
function check_product(Coupon_id,Project_id,coupon_report,out_box){
    object=document.getElementById("product-"+Project_id)
    if(!object){
        coupon_message_reset(1,"Coupon Product Not Found")
    }else{
        if(coupon_report[0].Mode==2){
            coupon_message_reset(1,coupon_report[0].Message)
            return
        }
        if(!confirm(coupon_report[0].Message)){
            window.location.reload()
            return
        }
        var id = object.className;
        var page = new FormData();
        page.append('Basket_id',id)
        page.append('Coupon_id',Coupon_id)
        page.append('DIR',1)
        var xhr = new XMLHttpRequest();
        xhr.open('POST', '/basket/coupon/', true);
        var csrftoken = getCookie('csrftoken');
        xhr.setRequestHeader('X-CSRFToken', csrftoken);
        xhr.onload = function() {
            if (xhr.status == 200) {
                var response = JSON.parse(xhr.responseText);
                if (response.Mode==143){
                    alert("Coupons more than quantity is not acceptable")
                    return
                }

                alert("Discount added successfully")
                window.location.reload()
            } else {
                console.error('Error add project');
            }
            };
            xhr.send(page);
    }
}


function urlManage(url,Mode){
    if(Mode==0){
        value=parseInt(prompt("How many coupons to remove?"))
        if(value){
            theurl=url+"&removeno="+value
            window.location=theurl
        }else{
            alert("Invalid input!!")
        }
    }else{
        if(confirm("Do you want to remove this item?")){
            window.location=url
        }
    }
}