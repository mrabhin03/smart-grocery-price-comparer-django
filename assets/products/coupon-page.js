
var prevous=0;
function marketselect(object,id){
    if(prevous!=0){
        prevous.classList.remove("active");
    }
    prevous=object;
    object.classList.add("active");
    var page = new FormData();
    page.append('page',id)
    var xhr = new XMLHttpRequest();
    xhr.open('POST', '/products/couponsView/', true);
    var csrftoken = getCookie('csrftoken');
    xhr.setRequestHeader('X-CSRFToken', csrftoken);
    xhr.onload = function() {
        if (xhr.status == 200) {
            document.getElementById("coupon-view").innerHTML=xhr.responseText
        } else {
            console.error('Error add project');
        }
        };
        xhr.send(page);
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