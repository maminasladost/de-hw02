from airflow.sdk import Param, dag, task


@dag(
    schedule=None,
    catchup=False,
    max_active_runs=1,
    params={"batch_id": Param(1, type="integer", enum=[1, 2])},
    render_template_as_native_obj=True,
)
def items_etl():
    @task
    def load_stg(batch_id):
        from items_pipeline import load_batch

        load_batch(batch_id)

    @task
    def update_ods(batch_id):
        from items_pipeline import merge_batch

        merge_batch(batch_id)

    @task
    def check_ods():
        from items_pipeline import check_items

        check_items()

    batch_id = "{{ params.batch_id }}"
    load_stg(batch_id) >> update_ods(batch_id) >> check_ods()


items_etl()
