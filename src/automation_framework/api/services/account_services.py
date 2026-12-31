from playwright.sync_api import APIRequestContext

from automation_framework.data.models.user_data import UserData

class AccountService:
    DELETE_ACCOUNT_PATH = "/api/deleteAccount"
    CREATE_ACCOUNT_PATH = "/api/createAccount"

    def __init__(self,request_context: APIRequestContext) -> None:
        self._request_context = request_context

    def delete_account_if_exists(self,*,email: str,password: str) -> None:
        response = self._request_context.delete(self.DELETE_ACCOUNT_PATH, 
                                                    form={
                                                        "email": email,
                                                        "password": password,
                                                    },)
        response_body = response.json()
        if(response.status != 200 or response_body.get("responseCode") != 200):
                raise RuntimeError(
                    "Account deletion failed."
                    f"HTTP status: {response.status},"
                    f"response:{response_body}"

                )

    def create_account(self, user: UserData) -> None:
        address = user.address

        response = self._request_context.post(
           self.CREATE_ACCOUNT_PATH,
           form={
            "name": user.name,
            "email": user.email,
            "password": user.password,
            "title": user.title,
            "birth_date": user.birth_day,
            "birth_month": user.birth_month,
            "birth_year": user.birth_year,
            "firstname": address.first_name,
            "lastname": address.last_name,
            "company": address.company,
            "address1": address.address_line_1,
            "address2": address.address_line_2,
            "country": address.country,
            "zipcode": address.postal_code,
            "state": address.state,
            "city": address.city,
            "mobile_number": address.mobile_number,
        },
    )

        response_body = response.json()

        if (
           not response.ok
           or response_body.get("responseCode") != 201
    ):
           raise RuntimeError(
            "Account creation failed. "
            f"HTTP status: {response.status}, "
            f"response: {response_body}"
        )    