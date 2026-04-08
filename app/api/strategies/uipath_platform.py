from datetime import datetime

from app.api.strategies.api_connector import ApiPlatform
from app.utils.http_request import HttpClient
from app.utils.parse_date import parse_string_to_date

class UiPathPlatform(ApiPlatform):
    '''Concrete class for UiPath API platform. Implements methods to authenticate and fetch data from UiPath Orchestrator.'''
    def __init__(self, credentials: dict):
        required_keys = [
            "client_id",
            "client_secret",
            "scope",
            "organization_id",
            "organization_name",
            "folder_name"
        ]

        # Validate that all required credentials are provided
        for key in required_keys:
            if key not in credentials:
                raise ValueError(f"Missing uipath required credential: {key}")

        print(credentials)
        self.__client_id = credentials["client_id"]
        self.__client_secret = credentials["client_secret"]
        self.__scope = credentials["scope"]
        self.__organization_id = credentials["organization_id"]
        self.__organization_name = credentials["organization_name"]
        self.__folder_name = credentials["folder_name"]
        self.__queue_id = credentials.get("queue_id", None)
        self.__base_url = f"https://cloud.uipath.com/{self.__organization_name}/{self.__folder_name}/odata/"
        self.__token = None
        print(f"New uipath client created urlbase: {self.__base_url}")

    async def _get_token(self) -> str:
        """
        Obtain an OAuth2 access token from UiPath Identity Server using client credentials.

        Returns:
            str: The access token string obtained from UiPath Identity Server.

    Raises:
        Exception: If the request fails, if the response does not contain
        an `access_token`, or if a network/request error occurs.
        """
        print("Obtaining UiPath token")
        # Prepare authentication data
        data = {
            "grant_type": "client_credentials",
            "client_id": self.__client_id,
            "client_secret": self.__client_secret,
            "scope": self.__scope
        }

        headers = {
            "Content-Type": "application/x-www-form-urlencoded"
        }   

        url = "https://cloud.uipath.com/identity_/connect/token"

        try:
            # Make token request to identity server
            response = await HttpClient.post(url, data=data, headers=headers)

            if not response["success"]:
                raise Exception(response['error'])

            return response["data"]["access_token"]
        except Exception as e:
            raise Exception(f"Error obtaining token: {e}")

    async def get_transactions_by_execution(
        self,
        start_execution_date: datetime,
        end_execution_date: datetime,
        status_filter: list[str]|None) -> list[dict]|None:
        """
        ******************************************************************************
        get_queue_items_by_execution retrieves queue items from UiPath Orchestrator
        within a specified execution date range, with optional inclusion of new items.

        Args:
            start_execution_date (datetime): Start date of the execution window.
            end_execution_date (datetime): End date of the execution window.
            return_new_items (bool): Whether to include items with Status = "New".

        Returns:
            list[dict]: A list of queue item dictionaries matching the criteria.

        Raises:
            Exception: If the Orchestrator API call fails or returns invalid data.

        Example:
            >>> start = datetime(2026, 1, 28, 0, 0, 0)
            >>> end = datetime(2026, 1, 28, 23, 59, 59)
            >>> items = get_queue_items_by_execution(start, end, return_new_items=True)
            >>> print(len(items))
            42
        ******************************************************************************
        """
        result_items = []
        skip = 0
        page_size=100
        max_pages=10
        
        for page in range(max_pages):
            print(f"Fetching queue {self.__queue_id} page {page + 1} (skip: {skip})...")
            responseJson = await self.fetch_queue_items(
                skip,
                page_size,
                status_filter=status_filter
            )
            page_items = responseJson["value"]

            last_item_added = False
            for index_item,item in enumerate(page_items):
                start_item_date = parse_string_to_date(item.get("StartProcessing"))
                end_item_date = parse_string_to_date(item.get("EndProcessing"))

                if ((start_item_date and start_item_date > start_execution_date and start_item_date < end_execution_date) or 
                    (not start_item_date and not end_item_date)
                    ):
                    result_items.append(item)
                    if index_item+ 1 == len(page_items):
                        print("last item added in page")
                        last_item_added = True

            # If the last element is within the execution, page 2 will need to be validated to look for more items
            print(f" Page {page + 1} processed, items collected so far: {len(result_items)}")
            if last_item_added:
                skip += page_size # Prepare for next page
            else:
                break
        
        print(f"Total items collected: {len(result_items)} from {page + 1} page(s)")
        return result_items

    async def get_count_trasactions(
        self,
        status_filter: list[str]|None = None) -> int:
        """
        ******************************************************************************
        get_queue_items_by_execution retrieves queue items from UiPath Orchestrator
        within a specified execution date range, with optional inclusion of new items.

        Args:
            start_execution_date (datetime): Start date of the execution window.
            end_execution_date (datetime): End date of the execution window.
            return_new_items (bool): Whether to include items with Status = "New".

        Returns:
            list[dict]: A list of queue item dictionaries matching the criteria.

        Raises:
            Exception: If the Orchestrator API call fails or returns invalid data.

        Example:
            >>> start = datetime(2026, 1, 28, 0, 0, 0)
            >>> end = datetime(2026, 1, 28, 23, 59, 59)
            >>> items = get_queue_items_by_execution(start, end, return_new_items=True)
            >>> print(len(items))
            42
        ******************************************************************************
        """
        print(f"Fetching count of transactions, queue {self.__queue_id} with status filter: {status_filter}...")
        responseJson = await self.fetch_queue_items(
            status_filter=status_filter
        )
        transactions_count = int(responseJson["@odata.count"])
        return transactions_count

    async def fetch_queue_items(
        self,
        skip=0,
        page_size=100,
        status_filter: list[str] = None
        ) -> dict:
        """
        ******************************************************************************
        The function queries the UiPath Orchestrator API (`/odata/QueueItems`) to fetch
        items belonging to a given queue. It supports pagination through the `skip` and
        `page_size` parameters.

        Args:
            skip (int): Number of records to skip for pagination.
            page_size (int, optional): Maximum number of records to return. Defaults to 100.
            status_filter (list[str], optional): List of status to filter the queue items.
                Valid status include: "New", "InProgress", "Failed", "Successful", "Abandoned", "Retried", "Deleted"

        Returns:
            dict: A JSON dictionary containing the queue items returned by the Orchestrator API.
                    The response includes a "value" key with the list of queue entries.

        Raises:
            Exception: If no data is found in the response or if an HTTP/network error occurs.
            requests.exceptions.RequestException: For network-related errors during the request.

        Example:
            >>> items = get_queue_item_from_orquestrator(
            ...     skip=0,
            ...     page_size=50
            ... )
            >>> print(items["value"][0]["Status"])
            "InProgress"
        ******************************************************************************
    """
        status_queue = {
            "New": 0,
            "InProgress": 1,
            "Failed": 2,
            "Successful": 3,
            "Abandoned": 4,
            "Retried": 5,
            "Deleted": 6,
            }
        if not self.__token:
            self.__token = await self._get_token()

        # Build URL with pagination
        print(f"Fetching queue items for Queue ID: {self.__queue_id}")
        url = f"{self.__base_url}QueueItems"
        
        headers = {
            "Authorization": f"Bearer {self.__token}",
            "Content-Type": "application/json",
            "X-UIPATH-OrganizationUnitId": self.__organization_id
        }

        # Build dynamic filter expression
        filter_expr = f"QueueDefinitionId eq {self.__queue_id}"

        if status_filter:
            # Convert status names to their corresponding numeric values for the API filter
            mapped = [str(status_queue[s]) for s in status_filter if s in status_queue]

            if len(mapped) == 1:
                filter_expr += f" and (Status eq '{mapped[0]}')"
            elif len(mapped) > 1:
                joined = ",".join(f"'{m}'" for m in mapped)
                filter_expr += f" and (Status in ({joined}))"

        params = {
            "$filter": filter_expr,
            "$top": page_size,
            "$skip": skip,
            "$count": "true"
        }

        try:
            response = await HttpClient.get(url, headers=headers , params=params)

            if not response["success"]:
                raise Exception(response['error'])

            responseJson = response["data"]

            if not responseJson:
                raise Exception(f"❌ No data found")
            
            return responseJson
        except Exception as e:
            raise Exception(f"❌ Error fetching page for queues: {e}")

    async def fetch_job_logs(
        self,
        job_key: str,
        level: int = 0,
        skip = 0,
        page_size = 100) -> dict:
        """
        ******************************************************************************
        The function queries the UiPath Orchestrator API (`/odata/RobotLogs`) to fetch
        logs associated with a given JobKey. It supports filtering by minimum log level
        and pagination through the `skip` and `page_size` parameters.

        The level parameter specifies the minimum log level to return:
            0 = trace (all)
            2 = info + warn + error + fatal
            3 = warn + error + fatal
            4 = error + fatal
            5 = fatal only

        Args:
            organization_name (str): The UiPath organization name in the cloud URL.
            folder_name (str): The UiPath folder name in the cloud URL.
            organization_id (str): The Organization Unit ID used in the request header.
            job_key (str): The unique identifier of the job whose logs are requested.
            token (str, optional): The OAuth2 bearer token for authentication.
            level (int, optional): Minimum log level filter. Defaults to 0 (all logs).
            skip (int, optional): Number of records to skip for pagination. Defaults to 0.
            page_size (int, optional): Maximum number of records to return. Defaults to 100.

        Returns:
            dict: A JSON dictionary containing the logs returned by the Orchestrator API.
                The response includes a "value" key with the list of log entries.

        Raises:
            Exception: If no data is found in the response or if an HTTP/network error occurs.
            requests.exceptions.RequestException: For network-related errors during the request.

        Example:
            >>> logs = fetch_job_logs(
            ...     organization_name="myOrg",
            ...     folder_name="myFolder",
            ...     organization_id="123456",
            ...     job_key="e825f6f2-3ca0-453f-9458-3d57166732c7",
            ...     token="eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...",
            ...     level=3,
            ...     skip=0,
            ...     page_size=50
            ... )
            >>> print(logs["value"][0]["Message"])
            "Set Transaction Progress: Object reference not set to an instance of an object."
        ******************************************************************************
        """
        if not self.__token:
            self.__token = await self._get_token()
        
        # Build URL with pagination
        print(f"Fetching job logs for Job Key: {job_key}")
        url = f"{self.__base_url}/RobotLogs"

        headers = {
            "Authorization": f"Bearer {self.__token}",
            "Content-Type": "application/json",
            "X-UIPATH-OrganizationUnitId": self.__organization_id
        }

        params = {
            "$filter": f"(JobKey eq {job_key}) and (Level ge '{level}')",
            "$top": page_size,
            "$skip": skip,
            "$count": "true",
        }

        try:
            response = await HttpClient.get(url, headers=headers , params=params)

            if not response["success"]:
                raise Exception(response['error'])
            
            responseJson = response["data"]

            if not responseJson:
                raise Exception(f"❌ No data found")
                
            return responseJson
        except Exception as e:
            raise Exception(f"❌ Error fetching page for job logs: {e}")