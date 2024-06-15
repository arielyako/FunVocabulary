function getLocalization() {
    return new Promise((resolve, reject) => {
        $.ajax({
            url: "/getLocalization",
            method: "GET",
            success: function(response) {
                resolve({
                    language: response["language"],
                    localization: response["localization"]
                });
            },
            error: function(error) {
                reject(error);
            }
        });
    });
}